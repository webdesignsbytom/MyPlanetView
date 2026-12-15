// Input rules for moments (docs/API.md "Moments"). Pure, so they're unit-tested.
import { isUuid, toDateOnly } from './travelValidation.js';

export const DATE_PRECISIONS = Object.freeze(['DAY', 'MONTH', 'YEAR']);
// A sanity range: grandparents' births to plans a lifetime ahead
export const MOMENT_YEAR_MIN = 1800;
export const MOMENT_YEAR_MAX = 2200;
export const MOMENT_TITLE_MAX = 120;
export const MOMENT_TEXT_MAX = 2000;
export const MOMENT_PLACE_MAX = 120;
// Chosen from the map's existing photos (nothing is uploaded)
export const MOMENT_PHOTOS_MAX = 20;
export const MOMENT_PAGE_DEFAULT = 30;
export const MOMENT_PAGE_MAX = 60;
// People met there who aren't on the map (15 Dec 2026, the user's wish: the "with" choices are
// "for adding extra people who you might of met on holiday", never the map's own people): their
// names as typed, at most 20 a moment (CHECK moment_people_met), each one line of up to 60
export const MOMENT_PEOPLE_MAX = 20;
export const MOMENT_PERSON_MAX = 60;

// Tags go, and so do control characters (line breaks too), the line and paragraph separators
// and the bidi controls (they can make the rest of a line read backwards), as in a display name
// (utils/displayName.js): each name is one plain line
const TAG = /<[^>]*>/g;
const NOT_IN_A_NAME = /[\p{Cc}\u{2028}\u{2029}\u{202A}-\u{202E}\u{2066}-\u{2069}]/gu;

/** One person's name as typed, cleaned: one line, single spaces, trimmed, at most MOMENT_PERSON_MAX characters; '' when nothing's left. */
export function cleanPersonName(value) {
  if (typeof value !== 'string') return '';
  const oneLine = value.replace(TAG, '').replace(NOT_IN_A_NAME, ' ').replace(/\s+/g, ' ').trim();
  // By code point, so a character outside the BMP (an emoji) is never cut in half
  return Array.from(oneLine).slice(0, MOMENT_PERSON_MAX).join('').trim();
}

/**
 * The people met, from a request body: a list of names, null or [] for none. Each is cleaned
 * (cleanPersonName), and empty ones and repeats (whatever their capitals) dropped, the first
 * kept. More than MOMENT_PEOPLE_MAX, or anything but a list of text, is refused.
 * -> `{ ok: true, value: undefined }` when missing (leave as is); `{ ok: true, value: [names] }`;
 *    `{ ok: false }` otherwise.
 */
export function parsePeopleMet(input) {
  if (input === undefined) return { ok: true, value: undefined };
  if (input === null) return { ok: true, value: [] };
  if (!Array.isArray(input) || input.length > MOMENT_PEOPLE_MAX || !input.every((name) => typeof name === 'string')) return { ok: false };
  const names = [];
  const seen = new Set();
  for (const name of input.map(cleanPersonName)) {
    const key = name.toLowerCase();
    if (!name || seen.has(key)) continue;
    seen.add(key);
    names.push(name);
  }
  return { ok: true, value: names };
}

// How fine each written form is: "2019" (a year), "2019-06" (a month), "2019-06-14" (a day)
const FINENESS = { YEAR: 1, MONTH: 2, DAY: 3 };
const WRITTEN = /^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$/;

/**
 * A moment's date from a request body: `happenedOn` is "YYYY", "YYYY-MM" or
 * "YYYY-MM-DD"; `datePrecision` (DAY, MONTH or YEAR) is optional and follows the form
 * when missing. It may be coarser than what's written ("2019-06-14" as a YEAR), never
 * finer ("2019" as a DAY). What's written must be a real date. A month or a year is
 * stored as its first day.
 * -> `{ ok: true, value: undefined }` when both are missing (leave as is);
 *    `{ ok: true, value: { happenedOn: null, datePrecision: null } }` for an undated note
 *    (`happenedOn` null or ""); `{ ok: true, value: { happenedOn: Date, datePrecision } }`;
 *    `{ ok: false }` otherwise (a precision sent alone included).
 */
export function parseMomentDate(happenedOn, datePrecision) {
  if (happenedOn === undefined) return datePrecision === undefined ? { ok: true, value: undefined } : { ok: false };
  if (happenedOn === null || happenedOn === '') {
    return datePrecision === undefined || datePrecision === null
      ? { ok: true, value: { happenedOn: null, datePrecision: null } }
      : { ok: false };
  }
  const match = typeof happenedOn === 'string' ? WRITTEN.exec(happenedOn) : null;
  if (!match) return { ok: false };
  const written = match[3] ? 'DAY' : match[2] ? 'MONTH' : 'YEAR';
  const precision = datePrecision ?? written;
  if (!DATE_PRECISIONS.includes(precision) || FINENESS[precision] > FINENESS[written]) return { ok: false };

  const year = Number(match[1]);
  const month = match[2] ? Number(match[2]) : 1;
  const day = match[3] ? Number(match[3]) : 1;
  if (year < MOMENT_YEAR_MIN || year > MOMENT_YEAR_MAX) return { ok: false };
  // What's written must exist (no 2019-02-31, no month 13)
  const asWritten = new Date(Date.UTC(year, month - 1, day));
  if (asWritten.getUTCMonth() !== month - 1 || asWritten.getUTCDate() !== day) return { ok: false };

  const stored = new Date(Date.UTC(year, precision === 'YEAR' ? 0 : month - 1, precision === 'DAY' ? day : 1));
  return { ok: true, value: { happenedOn: stored, datePrecision: precision } };
}

// The list's order is (happenedOn, id), oldest first, undated last; a page's cursor is
// its last moment's place in that order: "<YYYY-MM-DD or undated>_<id>". Opaque to the
// client, and it still works when that moment has been deleted meanwhile.
const UNDATED = 'undated';
const CURSOR = /^(\d{4}-\d{2}-\d{2}|undated)_(.+)$/;

/** The cursor after `moment` (`{ id, happenedOn }`). */
export const momentCursor = (moment) => `${toDateOnly(moment.happenedOn) ?? UNDATED}_${moment.id}`;

/**
 * A cursor from the query string -> `{ ok: true, value: { happenedOn: Date | null, id } }`,
 * `{ ok: true, value: undefined }` when there's none, or `{ ok: false }`.
 */
export function parseMomentCursor(input) {
  if (input === undefined || input === '') return { ok: true, value: undefined };
  const match = typeof input === 'string' ? CURSOR.exec(input) : null;
  if (!match || !isUuid(match[2])) return { ok: false };
  if (match[1] === UNDATED) return { ok: true, value: { happenedOn: null, id: match[2] } };
  const date = new Date(`${match[1]}T00:00:00.000Z`);
  if (Number.isNaN(date.getTime()) || toDateOnly(date) !== match[1]) return { ok: false };
  return { ok: true, value: { happenedOn: date, id: match[2] } };
}
