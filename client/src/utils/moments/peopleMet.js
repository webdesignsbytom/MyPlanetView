// The people met on a moment who aren't on the map (15 Dec 2026, the user's wish: the "with"
// choices are "for adding extra people who you might of met on holiday", never the map's own
// people): names as typed. The server's rules copied (server/src/utils/moments.js
// cleanPersonName, parsePeopleMet; a test compares them), for the form and the mock.
import { MOMENT_PEOPLE_MAX, MOMENT_PERSON_MAX } from './momentKinds';
import { othersOnMap } from '@/utils/map/mapPeople';

// Tags go, and so do control characters (line breaks too), the line and paragraph separators
// and the bidi controls: each name is one plain line
const TAG = /<[^>]*>/g;
const NOT_IN_A_NAME = /[\p{Cc}\u{2028}\u{2029}\u{202A}-\u{202E}\u{2066}-\u{2069}]/gu;

/** One person's name as typed, cleaned: one line, single spaces, trimmed, at most MOMENT_PERSON_MAX characters; '' when nothing's left. */
export function cleanPersonName(value) {
  if (typeof value !== 'string') return '';
  const oneLine = value.replace(TAG, '').replace(NOT_IN_A_NAME, ' ').replace(/\s+/g, ' ').trim();
  return Array.from(oneLine).slice(0, MOMENT_PERSON_MAX).join('').trim();
}

/**
 * The people met, from a request body (the mock): a list of names, null or [] for none, each
 * cleaned, empty ones and repeats (whatever their capitals) dropped. More than
 * MOMENT_PEOPLE_MAX, or anything but a list of text, is refused.
 * -> `{ ok: true, value: undefined }` when missing; `{ ok: true, value: [names] }`; `{ ok: false }`.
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

const sameName = (a, b) => a.toLowerCase() === b.toLowerCase();

/** `names` with `typed` added at the end, cleaned; the same list when it's empty, there already (whatever its capitals) or the list is full. */
export function addPerson(names, typed) {
  const name = cleanPersonName(typed);
  if (!name || names.length >= MOMENT_PEOPLE_MAX || names.some((other) => sameName(other, name))) return names;
  return [...names, name];
}

/** "Ana", "Ana and Pedro", "Ana, Pedro and Luka". */
export const listNames = (names) => (names.length < 3 ? names.join(' and ') : `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`);

/**
 * Who a moment was with, as its card says it: the map's other travellers on it (never the
 * map's own people, whose every moment it is: utils/map/mapPeople.js), then the people met
 * there, by name.
 */
export function momentCompany(moment, travellers = []) {
  const others = othersOnMap(travellers);
  const onMap = (moment?.travellerIds || []).map((id) => others.find((traveller) => traveller.id === id)?.name).filter(Boolean);
  return [...onMap, ...(moment?.peopleMet || [])];
}
