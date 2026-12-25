import saved from './covers.json';

const savedIds = new Set(saved);

// Uses our own copy of a cover when there is one (see scripts/covers.mjs)
export function coverSrc(url: string): string {
  const id = Number(url.match(/openlibrary\.org\/b\/id\/(\d+)/)?.[1]);
  return savedIds.has(id) ? `/covers/${id}.webp` : url;
}
