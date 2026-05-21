#!/usr/bin/env python3
"""Render terminal commands and output as a polished SVG or high-res PNG."""

from __future__ import annotations

import argparse
import html
import re
import shlex
import subprocess
import sys
from pathlib import Path


THEME = {
    "terminal": "#0b0f14",
    "border": "#2b3440",
    "prompt": "#7dd3fc",
    "command": "#e5e7eb",
    "binary": "#93c5fd",
    "option": "#facc15",
    "string": "#86efac",
    "operator": "#f0abfc",
    "number": "#fdba74",
    "header": "#c4b5fd",
    "success": "#86efac",
    "warning": "#fde68a",
    "error": "#fca5a5",
    "output": "#d1d5db",
}

FONT_FAMILY = "DejaVu Sans Mono, Consolas, Menlo, monospace"
FONT_SIZE = 18
LINE_HEIGHT = 30
CHAR_WIDTH = 10.8
PADDING_X = 32
PADDING_Y = 30
BLOCK_GAP = 10


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def tokenize_command(command: str) -> list[tuple[str, str]]:
    try:
        shlex.split(command, posix=True)
    except ValueError:
        pass

    spans: list[tuple[str, str]] = [("$ ", "prompt")]
    first_word = True

    for match in re.finditer(r"\S+|\s+", command):
        token = match.group(0)
        if token.isspace():
            spans.append((token, "command"))
            continue

        bare = token.strip("'\"")
        if first_word:
            role = "binary"
            first_word = False
        elif bare.startswith("-"):
            role = "option"
        elif bare in {"|", ">", ">>", "<", "&&", "||", ";"}:
            role = "operator"
        elif token.startswith(('"', "'")) or token.endswith(('"', "'")):
            role = "string"
        elif re.fullmatch(r"\d+(\.\d+)?", bare):
            role = "number"
        elif "=" in bare:
            role = "string"
        else:
            role = "command"

        spans.append((token, role))

    return spans


def classify_output_token(token: str, line: str) -> str:
    lowered = token.lower()
    if re.fullmatch(r"[A-Z][A-Z0-9 _-]{2,}", line.strip()):
        return "header"
    if lowered in {"up", "running", "healthy", "created", "exited", "true", "ok"}:
        return "success"
    if lowered in {"restarting", "starting", "pending", "warning"}:
        return "warning"
    if lowered in {"error", "failed", "unhealthy", "false", "denied"}:
        return "error"
    if re.fullmatch(r"\d+(\.\d+)?", token) or re.fullmatch(r"[0-9a-f]{6,}", token):
        return "number"
    if re.fullmatch(r"\d+(/\w+)?", token) or (":" in token and any(ch.isdigit() for ch in token)):
        return "number"
    if token.startswith(("/", "./", "../")):
        return "string"
    return "output"


def tokenize_output_line(line: str) -> list[tuple[str, str]]:
    spans: list[tuple[str, str]] = []
    for match in re.finditer(r"\S+|\s+", line):
        token = match.group(0)
        role = "output" if token.isspace() else classify_output_token(token, line)
        spans.append((token, role))
    return spans


def render_line(y: int, spans: list[tuple[str, str]]) -> str:
    bits = [
        f'  <text x="{PADDING_X}" y="{y}" font-family="{FONT_FAMILY}" '
        f'font-size="{FONT_SIZE}" xml:space="preserve">'
    ]
    for text, role in spans:
        bits.append(f'<tspan fill="{THEME[role]}">{esc(text)}</tspan>')
    bits.append("</text>")
    return "".join(bits)


def render_svg_blocks(blocks: list[tuple[str, str]]) -> str:
    all_lines: list[str] = []
    line_count = 0
    for command, output in blocks:
        output_lines = output.rstrip("\n").splitlines()
        all_lines.extend(["$ " + command, *output_lines])
        line_count += 1 + len(output_lines)

    max_chars = max((len(line) for line in all_lines), default=0)
    gap_count = max(0, len(blocks) - 1)
    width = max(720, int(PADDING_X * 2 + max_chars * CHAR_WIDTH + 28))
    height = max(170, PADDING_Y * 2 + line_count * LINE_HEIGHT + gap_count * BLOCK_GAP + 28)
    terminal_w = width - 40
    terminal_h = height - 40
    y = 66

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        'aria-label="Screenshot of terminal command output">',
        f'  <rect x="20" y="20" width="{terminal_w}" height="{terminal_h}" rx="8" '
        f'fill="{THEME["terminal"]}" stroke="{THEME["border"]}"/>',
    ]

    for index, (command, output) in enumerate(blocks):
        if index > 0:
            y += BLOCK_GAP
        lines.append(render_line(y, tokenize_command(command)))

        for line in output.rstrip("\n").splitlines():
            y += LINE_HEIGHT
            lines.append(render_line(y, tokenize_output_line(line)))

        y += LINE_HEIGHT

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def parse_transcript(text: str) -> list[tuple[str, str]]:
    blocks: list[tuple[str, str]] = []
    command: str | None = None
    output_lines: list[str] = []

    for line in text.splitlines():
        if line.startswith("$ "):
            if command is not None:
                blocks.append((command, "\n".join(output_lines)))
            command = line[2:]
            output_lines = []
        elif command is not None:
            output_lines.append(line)
        elif line.strip():
            raise SystemExit("Transcript mode expects command lines to start with '$ '.")

    if command is not None:
        blocks.append((command, "\n".join(output_lines)))

    if not blocks:
        raise SystemExit("No commands found. Use --command or pipe a transcript with '$ ' prompts.")

    return blocks


def render_png_from_svg(svg: str, output_path: Path, scale: int) -> None:
    converter = Path(__file__).with_name("svg_to_png.mjs")
    if not converter.exists():
        raise SystemExit(f"Missing converter: {converter}")
    subprocess.run(
        ["node", str(converter), "-", str(output_path), str(scale)],
        input=svg,
        text=True,
        check=True,
    )


def read_input(args: argparse.Namespace) -> str:
    if args.output_file:
        return Path(args.output_file).read_text(encoding="utf-8")
    if args.text:
        return " ".join(args.text)
    return sys.stdin.read()


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a syntax-highlighted terminal screenshot.")
    parser.add_argument(
        "-c",
        "--command",
        help="Command shown after the prompt. If omitted, stdin is parsed as a '$ command' transcript.",
    )
    parser.add_argument("-o", "--output", default="terminal-screenshot.png", help="PNG or SVG file to write.")
    parser.add_argument("--output-file", help="Read command output or transcript from a file instead of stdin.")
    parser.add_argument("--scale", type=int, default=4, help="PNG scale factor. Higher values create larger images.")
    parser.add_argument("text", nargs="*", help="Command output text. If omitted, stdin is used.")
    args = parser.parse_args()

    input_text = read_input(args)
    blocks = [(args.command, input_text)] if args.command else parse_transcript(input_text)
    svg = render_svg_blocks(blocks)
    output_path = Path(args.output)

    if output_path.suffix.lower() == ".svg":
        output_path.write_text(svg, encoding="utf-8")
    else:
        render_png_from_svg(svg, output_path, max(1, args.scale))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
