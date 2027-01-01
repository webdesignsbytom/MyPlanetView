// A traveller's passport page (25 Nov 2026, the user's wish: "improve passport page for user
// avatars and info"; docs/API.md "Passport"): their photo's crop, their drawn signature, the
// made-up passport number, and the server's rules copied (server/src/utils/travellerPassport.js;
// a test compares them), for the dialogs.
import { clamp } from '../functions/numbers.js';
import { MB } from '../functions/sizes.js';

export const SIGNATURE_WIDTH = 300;
export const SIGNATURE_HEIGHT = 100;
export const SIGNATURE_MAX_LENGTH = 20000;
export const PORTRAIT_ZOOM_MIN = 1;
export const PORTRAIT_ZOOM_MAX = 4;

const round = (n, places) => Number(n.toFixed(places));

/**
 * How a passport photo sits in its box: covering it, its focus (0 to 1 across and down) at the
 * same place in the box, and zoomed about that point, so the box is always full. -> a style for
 * the <img> (object-fit cover)
 */
export function portraitStyle(photo) {
  const x = `${round(clamp(photo?.focusX ?? 0.5, 0, 1) * 100, 1)}%`;
  const y = `${round(clamp(photo?.focusY ?? 0.5, 0, 1) * 100, 1)}%`;
  const zoom = clamp(photo?.zoom ?? 1, PORTRAIT_ZOOM_MIN, PORTRAIT_ZOOM_MAX);
  return { objectPosition: `${x} ${y}`, transformOrigin: `${x} ${y}`, transform: `scale(${zoom})` };
}

/**
 * The crop moved by a drag of `dx`, `dy` pixels in a box `width` × `height`: the photo follows the
 * pointer, so its focus goes the other way, less far the more it's zoomed. -> `{ focusX, focusY }`
 */
export function dragFocus({ focusX, focusY, zoom }, { dx, dy, width, height }) {
  const scale = Math.max(PORTRAIT_ZOOM_MIN, zoom);
  return {
    focusX: round(clamp(focusX - dx / (Math.max(width, 1) * scale), 0, 1), 3),
    focusY: round(clamp(focusY - dy / (Math.max(height, 1) * scale), 0, 1), 3),
  };
}

/**
 * The made-up passport number on a traveller's page: two letters and seven digits, the same for
 * them every time (from their id), nothing to do with any real document or code.
 */
export function passportNumber(id) {
  let hash = 2166136261;
  for (const char of String(id)) {
    hash ^= char.charCodeAt(0);
    hash = Math.imul(hash, 16777619) >>> 0;
  }
  return `MP${String(hash % 10000000).padStart(7, '0')}`;
}

/** A traveller's whole name, first then last (27 Nov 2026: the last name is optional): "Tom Brock", "Gigie". */
export const fullName = (traveller) => [traveller?.name, traveller?.lastName].map((part) => (part || '').trim()).filter(Boolean).join(' ');

/**
 * The machine-readable line at the foot of a real photo page, from the travellers' names, each
 * surname first as a passport writes it ("P<MPV<<BROCK<<TOM<<GIGIE<<<…", 44 characters):
 * decoration only.
 */
export const machineLine = (travellers) =>
  `P<MPV<<${travellers
    .map((t) => [t.lastName, t.name].map((part) => (part || '').toUpperCase().replace(/[^A-Z]+/g, '<')).filter((part) => part.replace(/</g, '')).join('<<'))
    .join('<<')}`
    .padEnd(44, '<')
    .slice(0, 44);

/**
 * Strokes drawn on the signature pad (each a list of `{ x, y }` in the 300 × 100 box) as the
 * path the server keeps: "M x y L x y …", to tenths, inside the box, points closer than a unit
 * left out; a tap is a dot (a line half a unit long). -> the path, or '' with nothing drawn
 */
export function strokesToPath(strokes) {
  const parts = [];
  for (const stroke of strokes) {
    const points = [];
    for (const point of stroke) {
      const x = round(clamp(point.x, 0, SIGNATURE_WIDTH), 1);
      const y = round(clamp(point.y, 0, SIGNATURE_HEIGHT), 1);
      const last = points[points.length - 1];
      if (!last || Math.hypot(x - last.x, y - last.y) >= 1) points.push({ x, y });
    }
    if (!points.length) continue;
    if (points.length === 1) points.push({ x: round(Math.min(points[0].x + 0.5, SIGNATURE_WIDTH), 1), y: points[0].y });
    parts.push(points.map((p, i) => `${i ? 'L' : 'M'}${p.x} ${p.y}`).join(''));
  }
  return parts.join('');
}

// The server's rules (server/src/utils/travellerPassport.js)

// A passport photo uploaded for the traveller alone (11 Dec 2026): what the server takes
export const PORTRAIT_PICTURE_TYPES = Object.freeze(['image/jpeg', 'image/webp', 'image/png']);
export const PORTRAIT_PICTURE_MAX_BYTES = 5 * MB;

/** When a traveller started travelling: the earliest start of their trips that aren't still planned. -> 'YYYY-MM-DD' or null */
export function travellingSince(trips) {
  let first = null;
  for (const trip of trips) {
    if (trip.status === 'PLANNED' || !trip.startDate) continue;
    const day = String(trip.startDate).slice(0, 10);
    if (!first || day < first) first = day;
  }
  return first;
}

