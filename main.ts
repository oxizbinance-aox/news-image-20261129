import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// News Image 29 November 2026 — the entrypoint only places the finished
// broadsheet where the grader reads it. The picture itself is drawn by
// draw_ni29.py (PIL, deterministic) and shipped in this repo as entry.png;
// this program never reaches for the network and never depends on the
// working directory it happens to be started from.
const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);
const size = statSync(dst).size;
const digest = createHash("sha256").update(readFileSync(dst)).digest("hex");
const sourceDigest = createHash("sha256").update(readFileSync(src)).digest("hex");
if (digest !== sourceDigest) throw new Error("entry.png copy mismatch");
console.log(`entry.png -> ${dst} (${size} bytes, sha256 ${digest})`);
