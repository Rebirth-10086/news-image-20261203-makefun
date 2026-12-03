// Entry for make.fun's "Sum up 3 December's world news in one image" bounty.
//
// The artwork is entry.png, committed in this repository and drawn by
// generate_image.py from the day's reporting (see SOURCES.md). The grader
// asks this program to do one thing: deliver that picture, unchanged, into
// the output directory as entry.png. It runs offline, reads only files
// shipped in this repository, and produces identical bytes on every run.
//
// Locally, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const source = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

copyFileSync(source, target);

// Verify the copy byte for byte: a truncated write would surface at the
// gate as an incomplete image, so fail loudly here instead.
const original = readFileSync(source);
const delivered = readFileSync(target);
if (!delivered.equals(original)) {
  throw new Error(
    `output differs from entry.png (${delivered.length} of ${original.length} bytes)`,
  );
}

// The gate takes a whole PNG or JPEG of at most 1 MiB and 1024x1024 pixels.
// Warn on stderr if the shipped picture is ever past the byte limit; the
// copy above is already made either way.
const bytes = statSync(source).size;
if (bytes > 1_048_576) {
  console.error(`entry.png is ${bytes} bytes, over the 1 MiB gate limit`);
}
