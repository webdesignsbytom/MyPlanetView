// The photo album's search (docs/API.md "Photo tags and search"; 15 Dec 2026, the user's wish: "a
// search by tag button" in the album, and the rest of docs/history/HISTORY.md job 11): what a search finds
// becomes a filter on the album's list, several at once ("France" and "sunset"), one of each kind.
// The server's rules are server/src/utils/photoSearch.js; the numbers here are copies of its
// (compared by a test), and the mock's copy of the rules is dev/mock/photoSearch.js.
import { pluralCount } from '../functions/plural.js';

export { PHOTO_TAG_MAX } from './photoTags';

// The words searched for: at most 60 characters
export const PHOTO_SEARCH_MAX = 60;
// Photos tagged at once ("Tag photos")
export const TAG_PHOTOS_MAX = 500;
// What a search finds, in the order listed
export const PHOTO_SEARCH_KINDS = Object.freeze(['tag', 'country', 'landmark', 'trip', 'year', 'moment', 'oneShot', 'caption']);
// How long the search waits after the last key before asking
export const SEARCH_DELAY_MS = 250;

// Each kind's heading in the search's list, and its name on a filter
export const SEARCH_KIND_HEADINGS = Object.freeze({
  tag: 'Tags',
  country: 'Places',
  landmark: 'Landmarks',
  trip: 'Trips',
  year: 'Years',
  moment: 'Moments',
  oneShot: 'Life’s One Shots',
  caption: 'Captions',
});
const KIND_NAMES = Object.freeze({
  tag: 'Tag',
  country: 'Place',
  landmark: 'Landmark',
  trip: 'Trip',
  year: 'Year',
  moment: 'Moment',
  oneShot: 'One Shot',
  caption: 'Caption',
});

/** "1 photo", "12 photos". */
export const photoCountWords = (count) => pluralCount(count, 'photo');

/** A search result's words in the list: a caption's search says what it is. */
export const resultWords = (result) => (result.kind === 'caption' ? `“${result.label}” in a caption` : result.label);

/** A chosen filter's words: "Tag: sunset", "Caption: “sun”". */
export const filterWords = (filter) => `${KIND_NAMES[filter.kind] ?? 'Filter'}: ${filter.kind === 'caption' ? `“${filter.label}”` : filter.label}`;

/** The filters with `result` chosen: it takes the place of a filter of its kind, else joins them. */
export function chooseFilter(filters, result) {
  const filter = { kind: result.kind, value: result.value, label: result.label };
  return filters.some((f) => f.kind === filter.kind) ? filters.map((f) => (f.kind === filter.kind ? filter : f)) : [...filters, filter];
}

/** The filters without the one of `kind`. */
export const dropFilter = (filters, kind) => filters.filter((filter) => filter.kind !== kind);

/** A tag as a filter (a tag pressed in the list of the map's tags). */
export const tagFilter = (tag) => ({ kind: 'tag', value: tag, label: tag });

/**
 * What the chosen filters ask a photo list for (usePhotoPage, getPhotoPage):
 * `{ country, tripId, search }`, `search` holding the rest (a year as its days, `shotTo` the next
 * year's first, not included). Nothing chosen: all empty.
 */
export function listFilters(filters) {
  const of = (kind) => filters.find((filter) => filter.kind === kind)?.value;
  const year = of('year');
  const search = {
    ...(of('tag') ? { tag: of('tag') } : {}),
    ...(of('caption') ? { q: of('caption') } : {}),
    ...(of('landmark') ? { landmark: of('landmark') } : {}),
    ...(year ? { shotFrom: `${year}-01-01`, shotTo: `${Number(year) + 1}-01-01` } : {}),
    ...(of('moment') ? { momentKind: of('moment') } : {}),
    ...(of('oneShot') ? { oneShot: of('oneShot') } : {}),
  };
  return { country: of('country'), tripId: of('trip'), search: Object.keys(search).length ? search : null };
}

/** A slideshow's source for the chosen filters on top of the album's (`{ mapId }` or `{ shareCode }`). */
export function searchShowSource(source, filters) {
  const { tripId, search } = listFilters(filters);
  return { ...source, ...(tripId ? { tripId } : {}), ...(search ? { search } : {}) };
}

/** The search's results in groups for the list, in PHOTO_SEARCH_KINDS order: `[{ kind, heading, results }]`. */
export function groupResults(results) {
  return PHOTO_SEARCH_KINDS.map((kind) => ({ kind, heading: SEARCH_KIND_HEADINGS[kind], results: results.filter((r) => r.kind === kind) })).filter(
    (group) => group.results.length,
  );
}

/** The chosen filters in a few words, for a slideshow's title: "sunset, France". */
export const filtersTitle = (filters) => filters.map((filter) => (filter.kind === 'caption' ? `“${filter.label}”` : filter.label)).join(', ');

/** What tagging did, in words: "12 photos tagged “sunset”. 2 had it already." */
export function taggedWords({ tag, tagged = 0, already = 0, full = 0 }) {
  const parts = [`${photoCountWords(tagged)} tagged “${tag}”.`];
  if (already) parts.push(`${photoCountWords(already)} had it already.`);
  if (full) parts.push(`${photoCountWords(full)} had 20 tags, the most a photo can have.`);
  return parts.join(' ');
}
