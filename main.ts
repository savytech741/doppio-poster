// Doppio poster entry for make.fun (Node 22, standard library only).
//
// The entry is the X post itself: an original poster about Doppio, the AI
// note taker for meetings, classes and calls, posted on X from a public
// account with the sponsor's caption and one of the entrant's make.fun play
// codes. POST.json at the repository root names that post's address.
//
// All this program has to do is copy POST.json from the repository to
// /output/POST.json, where the gate reads it. It also reports the poster's
// file so a human running it locally can see what the post carries.
//
// Run locally:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const POSTER_FILE = "poster.png";

function fail(message: string): never {
  console.error(`doppio-poster: ${message}`);
  process.exit(1);
}

mkdirSync(OUTPUT_DIR, { recursive: true });

const postPath = join(BOT_DIR, "POST.json");
if (!existsSync(postPath)) fail(`POST.json not found in ${BOT_DIR}`);
let post: { url?: unknown };
try {
  post = JSON.parse(readFileSync(postPath, "utf8")) as { url?: unknown };
} catch (err) {
  fail(`POST.json is not valid JSON: ${(err as Error).message}`);
}
if (typeof post.url !== "string" || !post.url.startsWith("https://")) {
  fail("POST.json must name the post with an https URL");
}

try {
  copyFileSync(postPath, join(OUTPUT_DIR, "POST.json"));
} catch (err) {
  fail(`POST.json could not be copied: ${(err as Error).message}`);
}

const posterPath = join(BOT_DIR, POSTER_FILE);
console.log(`poster: ${existsSync(posterPath) ? posterPath : "(missing)"}`);
console.log(`post: ${post.url}`);
console.log(`wrote ${join(OUTPUT_DIR, "POST.json")}`);
