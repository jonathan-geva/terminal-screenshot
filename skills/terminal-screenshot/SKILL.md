---
name: terminal-screenshot
description: Create polished terminal screenshots from shell commands and outputs. Use when Codex needs to show terminal command output as a clean screenshot image, render one or many command/output blocks into a high-resolution PNG or SVG, preserve transparent outer background, or generate a reproducible terminal transcript graphic instead of using a live GUI screenshot.
---

# Terminal Screenshot

## Quick Start

Use the bundled renderer when asked to make a screenshot of terminal commands or command output.

Renderer:

```bash
${CODEX_HOME:-$HOME/.codex}/skills/terminal-screenshot/scripts/terminal_screenshot.py
```

The renderer writes high-resolution PNG by default. It also supports SVG when the output path ends in `.svg`.

## Single Command

Pipe the exact command output to the renderer and pass the command with `--command`:

```bash
docker ps -a | ${CODEX_HOME:-$HOME/.codex}/skills/terminal-screenshot/scripts/terminal_screenshot.py \
  --command "docker ps -a" \
  --output docker-ps-a-screenshot.png \
  --scale 4
```

## Multiple Commands

For multiple command/output blocks in one image, pipe a transcript where each command line starts with `$ `:

```bash
cat transcript.txt | ${CODEX_HOME:-$HOME/.codex}/skills/terminal-screenshot/scripts/terminal_screenshot.py \
  --output terminal-session.png \
  --scale 4
```

Transcript format:

```text
$ docker ps -a
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
$ kubectl get pods -A
NAMESPACE     NAME       READY   STATUS    RESTARTS   AGE
default       api-0      1/1     Running   0          4m
$ pwd
/workspace/project
```

## Dependency Setup

PNG conversion uses `@resvg/resvg-js` so the PNG is rasterized from the smooth SVG renderer.

If `node_modules` is missing in the skill directory, run:

```bash
cd ${CODEX_HOME:-$HOME/.codex}/skills/terminal-screenshot
npm install
```

If network access is sandboxed and `npm install` fails with DNS or registry errors, rerun it with the required approval.

## Output Rules

- Prefer PNG output for user-facing screenshots.
- Use `--scale 4` as the default high-resolution setting.
- Increase to `--scale 6` when the user explicitly asks for extra high resolution.
- Use SVG output only when the user asks for editable/vector output or when PNG conversion is blocked.
- Keep the outer background transparent.
- Save the output in the folder requested by the user, normally the current working directory.

## Verification

After generating the image:

```bash
file output.png
```

Expect `PNG image data` with `RGBA`, confirming the transparent alpha channel is present. When practical, use the image viewer tool to visually check the screenshot.
