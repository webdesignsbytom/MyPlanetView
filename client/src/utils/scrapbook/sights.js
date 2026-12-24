// The scrapbook page (15 Dec 2026, the user's wish: "a page with a list of the wonders you have
// seen. The model as the main image. Some information about it. Then your photos"): the rules,
// kept pure. The sights seen are the map's passport stamps (a confirmed photo or a "been here"
// tick; docs/API.md "Passport"), each a ring binder scrapbook page; the rest are the landmarks
// still to see, in a grey grid under them (components/scrapbook/).
// Utils
import { countryName } from '@/utils/map/countries';
import { hashOf } from '@/utils/passport/passportBook';
import { formatDay } from '@/utils/functions/dates';
import { formatMomentDate } from '@/utils/moments/momentDates';
import { SCRAPBOOK_SHEETS, SCRAPBOOK_SPOTS, SCRAPBOOK_TILE } from './scrapbookSheets';

/** The page's "Sort by" choices: the order of visit first (the user: "In order of visit"). */
export const SCRAPBOOK_SORTS = Object.freeze([
  { value: 'date', label: 'Date seen' },
  { value: 'name', label: 'Name' },
  { value: 'country', label: 'Country' },
]);
export const DEFAULT_SCRAPBOOK_SORT = 'date';
export const isScrapbookSort = (value) => SCRAPBOOK_SORTS.some((sort) => sort.value === value);

// The photos a page shows as prints; "All N photos" opens the rest
export const SCRAPBOOK_PRINTS = 6;

const byName = new Intl.Collator('en', { sensitivity: 'base' });

/**
 * The sights seen on a map, from its passport: every stamp, with its page's place
 * (`countryCode`) and its place in the passport's order (`order`: pages by first visit, stamps
 * in the order stamped). A landmark is on one page only.
 */
export function seenSights(passport) {
  const seen = [];
  const ids = new Set();
  for (const page of passport?.pages || []) {
    for (const stamp of page.stamps || []) {
      if (ids.has(stamp.landmarkId)) continue;
      ids.add(stamp.landmarkId);
      seen.push({ ...stamp, countryCode: page.countryCode, order: seen.length });
    }
  }
  return seen;
}

// The day a sight was first seen, comparable as text ('2019-04-12'), or null
const seenDay = (sight) => (sight.stampedOn ? String(sight.stampedOn).slice(0, 10) : null);

function byDateSeen(a, b) {
  const dayA = seenDay(a);
  const dayB = seenDay(b);
  if (dayA && dayB && dayA !== dayB) return dayA < dayB ? -1 : 1;
  // Undated last, in the passport's order
  if (Boolean(dayA) !== Boolean(dayB)) return dayA ? -1 : 1;
  return a.order - b.order;
}

/**
 * The sights seen in the order chosen: `date` the day each was first seen (its earliest photo,
 * else the day it was ticked), oldest first, undated last; `name` A to Z; `country` by the
 * place's name, then by date. A new array.
 */
export function sortSeen(sights, by = DEFAULT_SCRAPBOOK_SORT) {
  const list = [...sights];
  if (by === 'name') return list.sort((a, b) => byName.compare(a.name, b.name) || byDateSeen(a, b));
  if (by === 'country') return list.sort((a, b) => byName.compare(countryName(a.countryCode), countryName(b.countryCode)) || byDateSeen(a, b));
  return list.sort(byDateSeen);
}

/**
 * The landmarks still to see (the landmarks reply, less those seen), in the order chosen:
 * `country` by the country's name, then the landmark's; otherwise by name (they have no date),
 * which is the order of the grid's sheets, so they load one after another as it scrolls.
 */
export function stillToSee(landmarks, seenIds, by = DEFAULT_SCRAPBOOK_SORT) {
  const list = (landmarks || []).filter((landmark) => !seenIds.has(landmark.id));
  if (by === 'country') {
    return list.sort((a, b) => byName.compare(countryName(a.countryCode), countryName(b.countryCode)) || byName.compare(a.name, b.name));
  }
  return list.sort((a, b) => byName.compare(a.name, b.name));
}

/** A print's tilt on its page, −3° to 3°, the same every visit. */
export const printTilt = (landmarkId, index) => (hashOf(`print:${landmarkId}:${index}`) % 61) / 10 - 3;

/** "25 of 1,366 seen". */
// Words compared without case or accents, the joined letters spelt out: "sacre coeur" finds
// Sacré-Cœur, "cote" Côte d'Ivoire
const fold = (text) =>
  String(text || '')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .replace(/œ/g, 'oe')
    .replace(/æ/g, 'ae')
    .replace(/ß/g, 'ss');

/**
 * Whether a sight is one the scrapbook's search asks for (24 Dec 2026, the user's wish: "a search
 * bar at the top to help find the card they want"): every word typed is in its name or its
 * country's, without case or accents. Nothing typed finds every sight.
 */
export function matchesSearch(sight, query) {
  const words = fold(query).split(/\s+/).filter(Boolean);
  if (!words.length) return true;
  const said = fold(`${sight.name} ${countryName(sight.countryCode)}`);
  return words.every((word) => said.includes(word));
}

export const seenCountWords = (seen, total) =>`${seen.toLocaleString('en-GB')} of ${total.toLocaleString('en-GB')} seen`;

/**
 * When a sight was first seen, as its page's card says it: `{ label, day }`, `label` "First seen"
 * for a photo's stamp (its earliest photo) or "Been here" for a tick (the day it was ticked),
 * `day` "12 Apr 2019"; null when it has no date.
 */
export function seenWhen(sight) {
  const day = formatDay(sight?.stampedOn ? String(sight.stampedOn) : '');
  if (!day) return null;
  return { label: sight.photoCount ? 'First seen' : 'Been here', day };
}

/** A moment at the sight, as the page's note lists it: "Engaged, Apr 2019". */
export const momentNoteWords = (moment) => {
  const when = formatMomentDate(moment);
  return when ? `${moment.title}, ${when}` : moment.title;
};

/**
 * A landmark's tile on the grey sheets (utils/scrapbook/scrapbookSheets.js, generated), or null when
 * it has no model yet: `{ modelId, sheet, x, y, width, height }`, `x`/`y` its corner on the sheet
 * in the sheet's pixels.
 */
export function sheetSpot(wikidataId) {
  const spot = wikidataId ? SCRAPBOOK_SPOTS[wikidataId] : null;
  if (!spot) return null;
  const [modelId, sheet, column, row] = spot;
  return { modelId, sheet, x: column * SCRAPBOOK_TILE.width, y: row * SCRAPBOOK_TILE.height, width: SCRAPBOOK_TILE.width, height: SCRAPBOOK_TILE.height };
}

/** A sheet's pictures and size, by its index, or null. */
export const scrapbookSheet = (index) => SCRAPBOOK_SHEETS[index] || null;
