// A photo's content hash (2 Jan 2027, the browser test run's finding 33: the photo scan uploaded
// photos that were on the map already; the user: "maybe we can segregate them on upload and say are
// you sure you want to add these duplicates?"). The browser works out a SHA-256 of each file as it
// was chosen, before any copy is made (the server never sees an Economy map's original), asks the
// map which are on it already (POST /maps/:mapId/photos/duplicates), and sends each photo's hash
// with its confirm, where it's kept (Photo.contentHash). A hash isn't a secret, but it's only ever
// matched against hashes the caller sent: no reply lists a map's hashes. Pure, so tested on its own
// (tests/contentHash.test.js).

// 64 hex characters, taken in either case and kept in lower case (the column's CHECK photo_content_hash)
const HASH = /^[0-9a-fA-F]{64}$/;
// One check's hashes at most (the client's utils/photos/duplicatePhotos.js DUPLICATE_CHECK_MAX
// sends a bigger pick in parts)
export const DUPLICATE_CHECK_MAX = 500;

/**
 * A photo's hash from a request: `{ ok: true, value }` (lower case; undefined when not given) or
 * `{ ok: false }`.
 */
export function parseContentHash(value) {
  if (value === undefined || value === null) return { ok: true, value: undefined };
  if (typeof value !== 'string' || !HASH.test(value)) return { ok: false };
  return { ok: true, value: value.toLowerCase() };
}

/**
 * The hashes of a duplicates check: 1 to DUPLICATE_CHECK_MAX, each a photo's hash. -> `{ hashes }`
 * (lower case, each once) or `{ error }`, a responses.js message key.
 */
export function parseContentHashes(list) {
  if (!Array.isArray(list) || !list.length) return { error: 'photoDuplicatesInvalid' };
  if (list.length > DUPLICATE_CHECK_MAX) return { error: 'photoDuplicatesTooMany' };
  const hashes = new Set();
  for (const item of list) {
    const hash = parseContentHash(item);
    if (!hash.ok || !hash.value) return { error: 'photoDuplicatesInvalid' };
    hashes.add(hash.value);
  }
  return { hashes: [...hashes] };
}
