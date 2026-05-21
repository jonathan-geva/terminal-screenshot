# Terminal Screenshot

Create clean, high-resolution terminal screenshots from command output.

The renderer builds a syntax-highlighted SVG first, then rasterizes it to PNG with
`@resvg/resvg-js`, so text stays smooth and the outer background stays transparent.

![Example terminal screenshot](examples/session.png)

## Features

- Single command screenshots
- Multi-command transcript screenshots
- High-resolution PNG output
- SVG output for editable/vector workflows
- Transparent outer background
- Lightweight Codex skill included

## Requirements

- Python 3.10+
- Node.js 18+
- npm

Install the renderer dependency:

```bash
npm install
```

## Single Command

Pipe command output into the renderer and pass the displayed command with
`--command`:

```bash
docker ps -a | ./terminal_screenshot.py \
  --command "docker ps -a" \
  --output docker-ps.png \
  --scale 4
```

Output:

![Docker example](examples/docker-ps.png)

## Multiple Commands

For a full terminal session, pipe a transcript where command lines start with
`$ `:

```bash
cat <<'EOF' | ./terminal_screenshot.py --output session.png --scale 4
$ docker ps -a
CONTAINER ID   IMAGE          COMMAND                  CREATED          STATUS          PORTS                    NAMES
a8c3f1e4d920   nginx:alpine   "nginx -g daemon..."     4 minutes ago    Up 4 minutes    0.0.0.0:8080->80/tcp     web
$ kubectl get pods -A
NAMESPACE     NAME       READY   STATUS    RESTARTS   AGE
default       api-0      1/1     Running   0          4m
$ pwd
/workspace/project
EOF
```

## Options

```text
-c, --command       Command shown after the prompt. Omit for transcript mode.
-o, --output        PNG or SVG file to write. Defaults to terminal-screenshot.png.
--output-file       Read command output or transcript from a file.
--scale             PNG scale factor. Defaults to 4.
```

Use `--scale 6` for larger PNGs. Use a `.svg` output path to skip PNG
conversion and save the vector image directly.

## Codex Skill

This repo includes a Codex skill at:

```text
skills/terminal-screenshot
```

To install it for Codex:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/terminal-screenshot "${CODEX_HOME:-$HOME/.codex}/skills/"
cd "${CODEX_HOME:-$HOME/.codex}/skills/terminal-screenshot"
npm install
```

After that, agents can use:

```text
$terminal-screenshot
```

Use the skill whenever an agent needs to turn terminal commands and output into
a polished screenshot artifact.

## License

MIT
