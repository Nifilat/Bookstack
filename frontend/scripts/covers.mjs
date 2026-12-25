// Saves small copies of the Open Library covers, which are slow to load from there.
// Run `npm run covers` after changing backend/books/catalogue.csv and importing it.
import { readdir, writeFile } from 'node:fs/promises';
import sharp from 'sharp';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';
const FOLDER = new URL('../public/covers/', import.meta.url);
const LIST = new URL('../lib/covers.json', import.meta.url);
const WIDTH = 400;
const AT_ONCE = 4;

async function savedIds() {
  return new Set((await readdir(FOLDER)).map((file) => Number(file.replace('.webp', ''))));
}

async function coverIds() {
  const ids = [];
  let page = `${API_URL}/books/`;
  while (page) {
    const { results, next } = await (await fetch(page)).json();
    ids.push(...results.map((book) => Number(book.cover_image.match(/openlibrary\.org\/b\/id\/(\d+)/)?.[1])));
    page = next;
  }
  return ids.filter(Boolean);
}

async function save(id) {
  const response = await fetch(`https://covers.openlibrary.org/b/id/${id}-L.jpg`, {
    signal: AbortSignal.timeout(40_000),
  });
  if (!response.ok) throw new Error(`status ${response.status}`);
  const image = sharp(Buffer.from(await response.arrayBuffer()));
  await image.resize({ width: WIDTH, withoutEnlargement: true }).webp({ quality: 78 }).toFile(new URL(`${id}.webp`, FOLDER).pathname);
}

const saved = await savedIds();
const missing = (await coverIds()).filter((id) => !saved.has(id));
console.log(`${missing.length} covers to save`);

await Promise.all(
  Array.from({ length: AT_ONCE }, async () => {
    for (let id = missing.pop(); id; id = missing.pop()) {
      await save(id).catch((error) => console.error(`Cover ${id} was not saved: ${error.message}`));
    }
  }),
);

const ids = [...(await savedIds())].filter(Boolean).sort((a, b) => a - b);
await writeFile(LIST, `${JSON.stringify(ids)}\n`);
console.log(`${ids.length} covers on this site`);
