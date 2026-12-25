// A traveller's passport page (25 Nov 2026, the user's wish: "improve passport page for user
// avatars and info"; docs/API.md "Passport"): a photo of them, one of the map's own photos
// cropped to the passport's photo box, and a signature drawn with a finger or a mouse. Pure,
// so tested on its own (tests/travellerPassport.test.js). The client's copy of the limits is
// client/src/utils/passport/travellerDetails.js.
import { MB } from './sizes.js';

// A signature is drawn in this box, and stored as an SVG path of straight strokes in it
export const SIGNATURE_WIDTH = 300;
export const SIGNATURE_HEIGHT = 100;
export const SIGNATURE_MAX_LENGTH = 20000;
// A photo's crop: its focus (0 to 1 across and down) stays put as it's zoomed in
export const PORTRAIT_ZOOM_MIN = 1;
export const PORTRAIT_ZOOM_MAX = 4;

// A passport photo uploaded for the traveller alone (11 Dec 2026, the user's wish: "i should
// also be allowed to upload one"): the browser draws it again at most 1,600 pixels on its long
// side, as WebP or JPEG (PNG allowed), saved within 50 minutes of its presign, as a photo is (the
// clean-up waits a day for these), and at most 10 presigned and never saved per user a day
export const PORTRAIT_PICTURE_TYPES = Object.freeze(['image/jpeg', 'image/webp', 'image/png']);
export const PORTRAIT_PICTURE_MAX_BYTES = 5 * MB;
export const PORTRAIT_PICTURE_SAVE_WINDOW_MINUTES = 50;
export const PORTRAIT_PICTURE_UNSAVED_LIMIT = 10;
const KEY_MAX_LENGTH = 512;

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const isNumber = (n) => typeof n === 'number' && Number.isFinite(n);
const round = (n, places) => Number(n.toFixed(places));

/**
 * The passport photo from a request: null takes it off; else one of `{ photoId }` (one of the
 * map's photos), `{ key }` (a picture uploaded for it: 11 Dec 2026) or `{ current: true }` (the
 * one it has, placed again), with `focusX?, focusY?, zoom?` (the middle and no zoom when left
 * out). -> `{ value }` (null, or the choice with the crop rounded to thousandths), or
 * `{ error: true }`
 */
export function parsePortrait(input) {
  if (input === null) return { value: null };
  if (!input || typeof input !== 'object' || Array.isArray(input)) return { error: true };
  const { photoId, key, current, focusX = 0.5, focusY = 0.5, zoom = PORTRAIT_ZOOM_MIN } = input;
  const given = [photoId !== undefined, key !== undefined, current !== undefined].filter(Boolean).length;
  if (given !== 1) return { error: true };
  let choice;
  if (photoId !== undefined) {
    if (typeof photoId !== 'string' || !UUID.test(photoId)) return { error: true };
    choice = { photoId };
  } else if (key !== undefined) {
    if (typeof key !== 'string' || !key || key.length > KEY_MAX_LENGTH) return { error: true };
    choice = { key };
  } else {
    if (current !== true) return { error: true };
    choice = { current: true };
  }
  if (![focusX, focusY, zoom].every(isNumber)) return { error: true };
  if (focusX < 0 || focusX > 1 || focusY < 0 || focusY > 1 || zoom < PORTRAIT_ZOOM_MIN || zoom > PORTRAIT_ZOOM_MAX) return { error: true };
  return { value: { ...choice, focusX: round(focusX, 3), focusY: round(focusY, 3), zoom: round(zoom, 3) } };
}

/**
 * An uploaded passport photo's presign request: its type and exact size.
 * -> null, or the problem: 'portraitPictureType', 'portraitPictureInvalid', 'portraitPictureTooLarge'
 */
export function checkPortraitPicture({ contentType, bytes }) {
  if (!PORTRAIT_PICTURE_TYPES.includes(contentType)) return 'portraitPictureType';
  if (!Number.isSafeInteger(bytes) || bytes <= 0) return 'portraitPictureInvalid';
  if (bytes > PORTRAIT_PICTURE_MAX_BYTES) return 'portraitPictureTooLarge';
  return null;
}

const COMMAND = /^([ML])\s*(-?\d+(?:\.\d+)?)[\s,]+(-?\d+(?:\.\d+)?)\s*$/;

/**
 * A signature from a request: null or '' takes it off; else an SVG path of straight strokes,
 * each starting with M and going on with L ("M10 50L12.5 48…"), every point inside the
 * 300 × 100 box, at most 20,000 characters, at least one line. -> `{ value }` (null, or the
 * path written the same way, to tenths), or `{ error: true }`
 */
export function parseSignature(input) {
  if (input === null || input === '') return { value: null };
  if (typeof input !== 'string' || input.length > SIGNATURE_MAX_LENGTH || !/^[ML0-9.,\s-]+$/.test(input)) return { error: true };
  const commands = input.trim().match(/[ML][^ML]*/g) ?? [];
  // Nothing may sit outside a command (text before the first M)
  if (!commands.length || commands.join('').length !== input.trim().length) return { error: true };
  const out = [];
  let lines = 0;
  for (const [i, chunk] of commands.entries()) {
    const match = COMMAND.exec(chunk);
    if (!match) return { error: true };
    const [, command, xText, yText] = match;
    const x = Number(xText);
    const y = Number(yText);
    if (x < 0 || x > SIGNATURE_WIDTH || y < 0 || y > SIGNATURE_HEIGHT) return { error: true };
    if (i === 0 && command !== 'M') return { error: true };
    if (command === 'L') lines += 1;
    out.push(`${command}${round(x, 1)} ${round(y, 1)}`);
  }
  if (!lines) return { error: true };
  const value = out.join('');
  return value.length > SIGNATURE_MAX_LENGTH ? { error: true } : { value };
}

/**
 * When a traveller started travelling, as their passport says: the earliest start of the trips
 * they were on that aren't still being planned. `trips`: `[{ status, startDate }]`.
 * -> a Date, or null
 */
export function travellingSince(trips) {
  let first = null;
  for (const trip of trips) {
    if (trip.status === 'PLANNED' || !trip.startDate) continue;
    const at = new Date(trip.startDate);
    if (!first || at < first) first = at;
  }
  return first;
}

/**
 * The order of the passport's travellers' pages (29 Nov 2026, the user's wish: "parents on the
 * first pages and children on as many pages as needed"; one passport per map, everyone in it):
 * the owner and co-owners first (each adult has their own login: `adultUserIds`), as the map
 * lists them; then the rest oldest first by date of birth; then those with none, as the map
 * lists them. `travellers` in the map's order (`[{ userId, birthDate }]`). The client's mock
 * keeps a copy (utils/passport/travellerOrder.js), compared by a test.
 */
export function passportTravellerOrder(travellers, adultUserIds = []) {
  const adults = new Set(adultUserIds.filter(Boolean));
  const rank = (traveller) => (traveller.userId && adults.has(traveller.userId) ? 0 : traveller.birthDate ? 1 : 2);
  const born = (traveller) => new Date(traveller.birthDate).getTime();
  return travellers
    .map((traveller, index) => ({ traveller, index }))
    .sort((a, b) => rank(a.traveller) - rank(b.traveller) || (rank(a.traveller) === 1 ? born(a.traveller) - born(b.traveller) : 0) || a.index - b.index)
    .map(({ traveller }) => traveller);
}
