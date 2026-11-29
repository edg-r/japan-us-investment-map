// Build the two production scripts from the readable sources:
//   vendor/d3-lite.min.js  only the d3 and topojson functions the app calls
//   js/app.bundle.js       i18n, model, cards, app and downloads, minified and
//                          concatenated as plain scripts (globals unchanged)
// Run from a folder with these installed:
//   npm i esbuild@0.24 d3-geo@3 d3-selection@3 d3-array@3 d3-scale@4 d3-interpolate@3 d3-brush@3 d3-axis@3 d3-delaunay@6 topojson-client@3
//   node /path/to/repo/scripts/build_js.mjs /path/to/repo
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(process.cwd() + "/");
const esbuild = require("esbuild");
const repo = path.resolve(process.argv[2] || ".");

const entry = `
import { select, pointer } from "d3-selection";
import { max, range, greatest, sum, rollups, group } from "d3-array";
import { scaleLinear, scaleSqrt } from "d3-scale";
import { interpolateRgbBasis } from "d3-interpolate";
import { geoPath, geoAlbers, geoConicEqualArea, geoMercator } from "d3-geo";
import { brushX } from "d3-brush";
import { axisLeft, axisBottom } from "d3-axis";
import { Delaunay } from "d3-delaunay";
import { feature, mesh } from "topojson-client";
window.d3 = { select, pointer, max, range, greatest, sum, rollups, group, scaleLinear, scaleSqrt,
  interpolateRgbBasis, geoPath, geoAlbers, geoConicEqualArea, geoMercator, brushX, axisLeft, axisBottom, Delaunay };
window.topojson = { feature, mesh };
`;
await esbuild.build({
  stdin: { contents: entry, resolveDir: process.cwd() }, bundle: true, minify: true, format: "iife",
  target: "es2019", legalComments: "none", outfile: path.join(repo, "vendor/d3-lite.min.js"),
});

const sources = ["js/i18n.js", "js/model.js", "js/cards.js", "js/app.js", "js/downloads.js"];
let out = "/* Built by scripts/build_js.mjs from " + sources.join(", ") + ". Edit the sources, not this file. */\n";
for (const file of sources) {
  const code = fs.readFileSync(path.join(repo, file), "utf8");
  const { code: min } = await esbuild.transform(code, { minify: true, target: "es2020", loader: "js", legalComments: "none" });
  out += min.trim() + (min.trim().endsWith(";") ? "\n" : ";\n");
}
fs.writeFileSync(path.join(repo, "js/app.bundle.js"), out);
for (const f of ["vendor/d3-lite.min.js", "js/app.bundle.js"]) console.log(f, fs.statSync(path.join(repo, f)).size);
