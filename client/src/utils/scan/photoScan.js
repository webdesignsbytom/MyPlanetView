// The photo scan from a folder (job 17, 10 Dec 2026, the user's priority; docs/API.md "The
// photo scan"). A folder of photos is read in the browser: only each photo's date and GPS
// position (readPhotoMeta, exifr's lite build: JPEG and HEIC), nothing uploaded. Each position
// finds its country as the server does (utils/map/countryLookup.js, the map's own shapes; a UK
// photo its nation too). Then the countries found, each with its first and last day, are
// coloured in with their first visits (the quick fill), and each country's photos can be
// uploaded, under the map's plan. Everything here is pure or takes what it calls, so it's
// tested on its own (tests/unit/utils/scan/photoScan.test.js).
import { readPhotoMeta } from '@/utils/photos/readPhotoMeta';
import { ORIGINAL_TYPES, isHeic } from '@/utils/photos/makePhotoCopies';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { UK } from '@/utils/map/ukNations';

// Photos read at once: exifr reads only a file's first few kilobytes, so the disk is the limit
export const SCAN_AT_ONCE = 6;
// Progress is said at most this often (a folder of thousands would re-render the page per photo)
const PROGRESS_EVERY_MS = 100;
// The days a first visit can be (the server's quick fill takes 1900 to tomorrow): a camera never
// set says 1 January 2000 or 1970, or a year ahead
const EARLIEST_DAY = '1900-01-01';
const SCAN_KEY_PREFIX = 'scan:photo:';

const PHOTO_NAME = /\.(jpe?g|jpe|heic|heif|png|webp)$/i;
const PHOTO_TYPES = ['image/jpeg', 'image/heic', 'image/heif', 'image/png', 'image/webp'];

/**
 * Whether a file of the folder is a photo the scan reads (by its name or type). Never a Mac's
 * "._" file beside each photo on a shared drive, which only names it.
 */
export const isPhotoFile = (file) => {
  const name = file?.name || '';
  if (name.startsWith('._')) return false;
  return PHOTO_NAME.test(name) || PHOTO_TYPES.includes((file?.type || '').toLowerCase());
};

/** Whether the site can upload it: JPEG, PNG or WebP (uploadPhoto's rule); never HEIC. */
export const canUpload = (file) => !isHeic(file) && ORIGINAL_TYPES.includes((file?.type || '').toLowerCase());

const pad = (n, width = 2) => String(n).padStart(width, '0');

/**
 * The time a photo was taken as its camera wrote it (EXIF has no time zone): exifr reads it as
 * this browser's local time, so the local parts of the date give it back. -> `YYYY-MM-DDTHH:mm:ss`
 * or null.
 */
export function wallClock(iso) {
  if (!iso) return null;
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  return `${pad(d.getFullYear(), 4)}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

/** The day a photo was taken, where it was taken: `YYYY-MM-DD` or null. */
export const takenDay = (iso) => wallClock(iso)?.slice(0, 10) ?? null;

/** Tomorrow by this browser's calendar, `YYYY-MM-DD` (a first visit may be no later). */
export function latestDay(now = new Date()) {
  const d = new Date(now.getTime() + 24 * 60 * 60 * 1000);
  return `${pad(d.getFullYear(), 4)}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** A day that can be a first visit (not a camera's unset clock): 1900 to tomorrow. */
export const usableDay = (day, now = new Date()) => Boolean(day) && day >= EARLIEST_DAY && day <= latestDay(now);

// A 128-bit hash of a short text, as 32 hex characters: four 32-bit FNV-1a passes with
// different seeds, each mixed at the end (no secure context needed, as crypto.subtle is)
function hash128(text) {
  let out = '';
  for (const seed of [0x811c9dc5, 0x01000193, 0x9e3779b9, 0x85ebca6b]) {
    let h = seed >>> 0;
    for (let i = 0; i < text.length; i += 1) {
      h ^= text.charCodeAt(i);
      h = Math.imul(h, 0x01000193) >>> 0;
    }
    h ^= h >>> 16;
    h = Math.imul(h, 0x85ebca6b) >>> 0;
    h ^= h >>> 13;
    h = Math.imul(h, 0xc2b2ae35) >>> 0;
    h ^= h >>> 16;
    out += (h >>> 0).toString(16).padStart(8, '0');
  }
  return out;
}

/**
 * A photo's scan key (the server's `scan:photo:<32 hex>`, unique per map): from its size, when
 * its camera says it was taken and where, so the same photo has the same key from any folder, in
 * any time zone, and a second scan offers only the ones not on the map.
 */
export function scanKey({ size, takenAt, latitude, longitude }) {
  return `${SCAN_KEY_PREFIX}${hash128(`${size}|${wallClock(takenAt) ?? ''}|${latitude.toFixed(5)},${longitude.toFixed(5)}`)}`;
}

/**
 * Where a position is: `{ country, nation }`, `country` a place code or null (at sea), `nation`
 * the UK's nation for a UK photo (or null), so a map that splits the UK can use it. The lookups
 * load on first use (the map's shapes; the nations' outlines only for a UK photo).
 */
export async function placeAt(latitude, longitude) {
  const { countryAtPosition } = await import('@/utils/map/countryLookup');
  const country = await countryAtPosition(latitude, longitude);
  if (country !== UK) return { country: country ?? null, nation: null };
  const { ukNationAt } = await import('@/utils/map/ukNationLookup');
  return { country, nation: ukNationAt(latitude, longitude) };
}

/** A photo's place on a map: its UK nation on a map that splits the UK, else its country. */
export const placeFor = (photo, splitUk) => (splitUk && photo.nation ? photo.nation : photo.country);

/**
 * Read `files` (a folder's, or chosen photos), a few at a time. `onProgress({ read, total,
 * found })` now and then; `signal` stops it, keeping what's been read. `readMeta` and `place`
 * are readPhotoMeta and placeAt unless a test gives its own.
 * -> `{ total, read, others, noLocation, atSea, found, stopped }`: `others` the files that
 * aren't photos, `found` each photo placed: `{ file, key, takenAt, day, latitude, longitude,
 * country, nation }` (`day` null when it has no usable date).
 */
export async function scanPhotos(files, { signal, onProgress, readMeta = readPhotoMeta, place = placeAt, atOnce = SCAN_AT_ONCE, now = new Date() } = {}) {
  const all = [...(files || [])];
  const photos = all.filter(isPhotoFile);
  const result = { total: photos.length, read: 0, others: all.length - photos.length, noLocation: 0, atSea: 0, found: [], stopped: false };
  let next = 0;
  let saidAt = 0;
  const say = (always) => {
    const at = Date.now();
    if (!always && at - saidAt < PROGRESS_EVERY_MS) return;
    saidAt = at;
    onProgress?.({ read: result.read, total: result.total, found: result.found.length });
  };

  const reader = async () => {
    while (next < photos.length && !signal?.aborted) {
      const file = photos[next];
      next += 1;
      const meta = await readMeta(file);
      if (meta.latitude == null || meta.longitude == null) result.noLocation += 1;
      else {
        const where = await place(meta.latitude, meta.longitude);
        if (!where.country) result.atSea += 1;
        else {
          const day = takenDay(meta.takenAt);
          result.found.push({
            file,
            key: scanKey({ size: file.size, takenAt: meta.takenAt, latitude: meta.latitude, longitude: meta.longitude }),
            takenAt: meta.takenAt,
            day: usableDay(day, now) ? day : null,
            latitude: meta.latitude,
            longitude: meta.longitude,
            country: where.country,
            nation: where.nation,
          });
        }
      }
      result.read += 1;
      say(false);
    }
  };

  say(true);
  await Promise.all(Array.from({ length: Math.min(atOnce, photos.length) }, reader));
  result.stopped = Boolean(signal?.aborted) && result.read < result.total;
  say(true);
  return result;
}

const nameOf = (code) => COUNTRY_BY_CODE[code]?.name ?? code;
// Oldest first; photos with no date after the dated ones
const byTaken = (a, b) => (a.takenAt && b.takenAt ? a.takenAt.localeCompare(b.takenAt) : a.takenAt ? -1 : b.takenAt ? 1 : 0);

/**
 * The countries found, as this map keeps places: `[{ code, name, count, firstDay, lastDay,
 * uploadable }]`, the earliest first visit first (those with no dated photo last, by name).
 */
export function scanCountries(found, { splitUk = false } = {}) {
  const byCode = new Map();
  for (const photo of found) {
    const code = placeFor(photo, splitUk);
    const row = byCode.get(code) ?? { code, name: nameOf(code), count: 0, firstDay: null, lastDay: null, uploadable: 0 };
    row.count += 1;
    if (canUpload(photo.file)) row.uploadable += 1;
    if (photo.day) {
      if (!row.firstDay || photo.day < row.firstDay) row.firstDay = photo.day;
      if (!row.lastDay || photo.day > row.lastDay) row.lastDay = photo.day;
    }
    byCode.set(code, row);
  }
  return [...byCode.values()].sort((a, b) => {
    if (a.firstDay && b.firstDay && a.firstDay !== b.firstDay) return a.firstDay < b.firstDay ? -1 : 1;
    if (Boolean(a.firstDay) !== Boolean(b.firstDay)) return a.firstDay ? -1 : 1;
    return a.name.localeCompare(b.name);
  });
}

/** The quick fill's `firstVisits` for the chosen countries: code -> its first day, where it has one. */
export const firstVisitsOf = (rows) => Object.fromEntries(rows.filter((row) => row.firstDay).map((row) => [row.code, row.firstDay]));

/**
 * What uploading each chosen country's photos would do, under the map's plan: `[{ code, name,
 * total, already, notUploadable, send, overCap, used, cap }]`. `already`: on the map from an
 * earlier scan (`keysOnMap`); `notUploadable`: HEIC (save as JPEG first); `send`: the rest, oldest
 * first, as many as the plan's photos per country leave room for (`cap`, `photoCounts` the map's
 * count of each country; no cap, no limit); `overCap`: the ones left out for that; `used` the
 * country's photos on the map now.
 */
export function uploadPlan(found, { codes, splitUk = false, keysOnMap = new Set(), photoCounts = null, cap = null }) {
  return codes.map((code) => {
    const photos = found.filter((photo) => placeFor(photo, splitUk) === code).sort(byTaken);
    const already = photos.filter((photo) => keysOnMap.has(photo.key));
    const rest = photos.filter((photo) => !keysOnMap.has(photo.key));
    const candidates = rest.filter((photo) => canUpload(photo.file));
    const used = photoCounts?.[code] ?? 0;
    const room = cap === null || cap === undefined ? candidates.length : Math.max(0, cap - used);
    const send = candidates.slice(0, room);
    return {
      code,
      name: nameOf(code),
      total: photos.length,
      already: already.length,
      notUploadable: rest.length - candidates.length,
      send,
      overCap: candidates.length - send.length,
      used,
      cap: cap ?? null,
    };
  });
}
