// Run after every build (npm run build). Warns when a page has a picture of its
// own (image, newsImage, photo, or videos) but no share picture yet, or when a
// share picture is listed for a page that no longer exists. Fix either by
// running `python3 scripts/make-share-cards.py` and committing what it writes.
// It only warns: the page still builds, and shares its section's logo card.

import { readFileSync, readdirSync, statSync } from "node:fs";
import path from "node:path";

const CONTENT = "content";
const manifest = JSON.parse(readFileSync("src/lib/share-images.json", "utf8"));

function* markdown(dir) {
  for (const name of readdirSync(dir)) {
    const full = path.join(dir, name);
    if (statSync(full).isDirectory()) yield* markdown(full);
    else if (name.endsWith(".md")) yield full;
  }
}

const missing = [];
const seen = new Set();
for (const file of markdown(CONTENT)) {
  const id = path.relative(CONTENT, file).replace(/\\/g, "/").replace(/\.md$/, "");
  seen.add(id);
  if (path.basename(file) === "_index.md") continue;
  const text = readFileSync(file, "utf8");
  const fm = text.startsWith("---") ? text.split("---")[1] : "";
  if (/^draft:\s*true/m.test(fm) || /^shareImage:/m.test(fm)) continue;
  const hasPicture = /^(image|newsImage|photo):/m.test(fm) || /^\s*-?\s*id:\s*['"]?[A-Za-z0-9_-]{11}/m.test(fm);
  if (hasPicture && !manifest[id]) missing.push(id);
}
const stale = Object.keys(manifest).filter((id) => !seen.has(id));

if (missing.length || stale.length) {
  console.warn("\n⚠ Share pictures are out of date. Run: python3 scripts/make-share-cards.py");
  for (const id of missing) console.warn(`  has a picture but no share picture: ${id}`);
  for (const id of stale) console.warn(`  share picture for a page that no longer exists: ${id}`);
} else {
  console.log(`Share pictures OK: ${Object.keys(manifest).length} pages with their own picture.`);
}
