// Photos already on the map (2 Jan 2027, the browser test run's finding 33: the photo scan uploaded
// the Paris and Rome photos a second time; the user: "maybe we can segregate them on upload and say
// are you sure you want to add these duplicates?"). A photo is known by the SHA-256 of its file as
// it was chosen, worked out here before any copy is made, as the server never sees an Economy map's
// original. Before an upload the chosen photos' hashes go to the map (POST
// /maps/:mapId/photos/duplicates), which says which are on it already; those are set aside and the
// person is asked once (DuplicatePhotosAsk), and each photo's hash then goes with its confirm
// (uploadPhoto.js), where it's kept. It's their choice: a check that fails lets everything go, as
// before. Videos are left out: a digest needs the whole file in memory (crypto.subtle has no
// streaming one), which for a 500 MB video is too much. Tested on its own
// (tests/unit/utils/photos/duplicatePhotos.test.js).
import { checkPhotoDuplicates } from '@/api/travelApi';
import { stopped } from '@/utils/import/patiently';
import { isVideoFile } from './videoFile';

// Files read and hashed at once: each is read whole (up to 50 MB), so a few at a time
export const HASH_AT_ONCE = 4;
// The server's most hashes in one check (server utils/contentHash.js DUPLICATE_CHECK_MAX)
export const DUPLICATE_CHECK_MAX = 500;

const number = (n) => Number(n).toLocaleString('en-GB');
const hex = (buffer) => Array.from(new Uint8Array(buffer), (byte) => byte.toString(16).padStart(2, '0')).join('');
// A real pause between batches (a task, not a microtask), so the page keeps answering
const breathe = () => new Promise((resolve) => setTimeout(resolve, 0));

/**
 * The SHA-256 of a file's bytes, as 64 lower-case hex characters; null where the browser can't
 * work it out (crypto.subtle is only there on https and localhost) or the file can't be read.
 */
export async function hashFile(file) {
  const subtle = globalThis.crypto?.subtle;
  if (typeof subtle?.digest !== 'function' || typeof file?.arrayBuffer !== 'function') return null;
  try {
    return hex(await subtle.digest('SHA-256', await file.arrayBuffer()));
  } catch {
    return null;
  }
}

/**
 * Hash `files` `atOnce` at a time, pausing between batches; `onProgress(done)` after each batch;
 * `signal` stops it (an AbortError). -> Map file -> hash (or null)
 */
export async function hashFiles(files, { atOnce = HASH_AT_ONCE, signal, onProgress, hash = hashFile } = {}) {
  const hashes = new Map();
  for (let start = 0; start < files.length; start += atOnce) {
    if (signal?.aborted) throw stopped();
    const batch = files.slice(start, start + atOnce);
    const results = await Promise.all(batch.map((file) => hash(file)));
    batch.forEach((file, i) => hashes.set(file, results[i]));
    onProgress?.(start + batch.length);
    if (start + atOnce < files.length) await breathe();
  }
  if (signal?.aborted) throw stopped();
  return hashes;
}

/** Which of `hashes` are on the map, asked DUPLICATE_CHECK_MAX at a time. -> Set */
export async function hashesOnMap(mapId, hashes, { tripId = null, check = checkPhotoDuplicates } = {}) {
  const unique = [...new Set(hashes.filter(Boolean))];
  const found = new Set();
  for (let start = 0; start < unique.length; start += DUPLICATE_CHECK_MAX) {
    const reply = await check(mapId, { hashes: unique.slice(start, start + DUPLICATE_CHECK_MAX), ...(tripId ? { tripId } : {}) });
    for (const hash of reply?.hashes ?? []) found.add(hash);
  }
  return found;
}

/**
 * The chosen files' photos hashed, and those already on the map set aside: `{ hashOf, duplicates }`
 * (`hashOf` photo file -> hash or null, for its upload; `duplicates` the files on the map, in the
 * order chosen). `tripId`: a trip page's uploader (a trip-only editor is told about that trip's
 * photos alone). A check that fails finds none; `signal` stops the hashing (an AbortError).
 */
export async function setAsideDuplicates({ mapId, tripId = null, files, signal, onProgress, check, hash }) {
  const photos = files.filter((file) => !isVideoFile(file));
  const hashOf = await hashFiles(photos, { signal, onProgress, hash });
  let onMap = new Set();
  try {
    onMap = await hashesOnMap(mapId, [...hashOf.values()], { tripId, check });
  } catch {
    // Never in the way: everything goes, as before the check
  }
  return { hashOf, duplicates: photos.filter((file) => onMap.has(hashOf.get(file))) };
}

/**
 * The confirm box's words for `count` of `total` chosen photos already on the map: `{ header,
 * message, others, addLabel, skipLabel }` (`others` null when every one is a repeat).
 */
export function duplicateWords(count, total) {
  const one = count === 1;
  let message;
  if (total === 1) message = 'This photo is already on this map. Add it again?';
  else if (count === total) message = `All ${number(total)} of these photos are already on this map. Add them again?`;
  else message = `${number(count)} of these ${number(total)} photos ${one ? 'is' : 'are'} already on this map. Add ${one ? 'it' : 'them'} again?`;
  const rest = total - count;
  return {
    header: 'Already on this map',
    message,
    others: rest > 0 ? (rest === 1 ? 'The other one uploads either way.' : `The other ${number(rest)} upload either way.`) : null,
    addLabel: one ? 'Add it anyway' : 'Add them anyway',
    skipLabel: one ? 'Skip it' : 'Skip them',
  };
}
