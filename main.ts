// Entry point for make.fun's "Sum up 3 December's world news in one
// image" bounty.
//
// The picture itself is entry.png, committed in this repository and
// composed by generate_image.py out of the day's reporting (the stories
// and their sources are listed in SOURCES.md). All the grader asks of
// this program is that it deliver that picture, byte for byte unchanged,
// into the output directory under the same name. The program runs
// offline, reads nothing outside this repository, and writes identical
// bytes on every run.
//
// To try it locally, point MAKEFUN_OUTPUT_DIR at a scratch directory:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const source = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

copyFileSync(source, target);

// Check the copy byte for byte before going any further: a truncated
// write would only surface at the gate as an incomplete image, so it is
// better to fail loudly here, where the cause is obvious.
const original = readFileSync(source);
const delivered = readFileSync(target);
if (!delivered.equals(original)) {
  throw new Error(
    `output differs from entry.png (${delivered.length} of ${original.length} bytes)`,
  );
}

// The gate accepts a complete PNG or JPEG of at most 1 MiB and
// 1024x1024 pixels. If the shipped picture is ever over the byte limit,
// say so on stderr — the copy above has already been made either way,
// and the warning is a diagnostic, not a failure.
const bytes = statSync(source).size;
if (bytes > 1_048_576) {
  console.error(`entry.png is ${bytes} bytes, over the 1 MiB gate limit`);
}
