// Entry for make.fun's "Sum up 3 December's world news in one image" bounty.
//
// The picture itself is entry.png, shipped in this repository (drawn by
// generate_image.py from the day's reporting — see SOURCES.md). This program
// does the one job the grader asks of it: copy that image, byte for byte, to
// the output directory as entry.png. It runs offline, reads nothing outside
// this repository, and writes identical bytes on every run.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const picture = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

copyFileSync(picture, target);

// Read the copy back and compare: a truncated write would fail the gate as
// an incomplete image, so fail loudly here instead of shipping it quietly.
const shipped = readFileSync(picture);
const written = readFileSync(target);
if (!written.equals(shipped)) {
  throw new Error(`output differs from entry.png (${written.length} of ${shipped.length} bytes)`);
}

// The gate accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024 pixels.
// Say so on stderr when the shipped picture is past a limit, so a local run
// warns before a submission does; the copy above happens either way.
const bytes = statSync(picture).size;
if (bytes > 1_048_576) {
  console.error(`entry.png is ${bytes} bytes, over the 1 MiB gate limit`);
}
