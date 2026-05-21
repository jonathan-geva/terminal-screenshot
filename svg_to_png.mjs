#!/usr/bin/env node
import { readFileSync, writeFileSync } from "node:fs";
import { Resvg } from "@resvg/resvg-js";

const [, , input, output, scaleArg = "4"] = process.argv;

if (!input || !output) {
  console.error("Usage: svg_to_png.mjs <input.svg|-> <output.png> [scale]");
  process.exit(2);
}

const scale = Math.max(1, Number.parseFloat(scaleArg) || 4);
const svg = input === "-" ? readFileSync(0, "utf8") : readFileSync(input, "utf8");

const renderer = new Resvg(svg, {
  fitTo: {
    mode: "zoom",
    value: scale,
  },
  font: {
    loadSystemFonts: true,
    defaultFontFamily: "DejaVu Sans Mono",
  },
});

writeFileSync(output, renderer.render().asPng());
