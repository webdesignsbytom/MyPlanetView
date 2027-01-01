// The words for each site badge (docs/API.md, "Badges and goals"). The server keeps the
// list and counts progress (server/src/utils/badges.js); it sends each badge's `key` and
// `group`, and the client names them here. A key the client doesn't know yet still shows,
// under a plain name, so a badge added on the server never breaks the page.
import { INHABITED_CONTINENTS, REGIONS } from '@/utils/constants/regions';
import { CONTINENT_LABELS } from '@/utils/map/countries';
import { listNames } from './goals';
import { collectionWords } from './collections';
import { yoursOr } from '@/utils/map/mapOwnerWords';

// The groups, in the order the suitcase shows them
export const BADGE_GROUPS = [
  { id: 'countries', label: 'Countries' },
  { id: 'continents', label: 'Continents' },
  { id: 'special', label: 'Special places' },
  { id: 'regions', label: 'Regions' },
  { id: 'landmarks', label: 'Landmarks' },
  // Bronze, silver and gold per country (24 Nov 2026; utils/achievements/collections.js)
  { id: 'collections', label: 'Country collections' },
  // Life's One Shots (24 Nov 2026; utils/oneShots/)
  { id: 'oneShots', label: 'Life’s One Shots' },
  // The capital cities ticked (10 Dec 2026; utils/map/capitalRules.js)
  { id: 'capitals', label: 'Capital cities' },
  // The bucket list ticked off (10 Dec 2026; utils/bucketList/), shown once the map has one
  { id: 'bucket', label: 'Bucket list' },
  // Friends challenges won (20 Dec 2026, docs/history/HISTORY.md job 23), shown once the map has counted in a finished one
  { id: 'challenges', label: 'Challenges won' },
  { id: 'photos', label: 'Photos' },
];

const COUNTRY_WORDS = { 1: 'First country', 5: 'Five countries', 10: 'Ten countries', 25: '25 countries', 50: '50 countries', 100: '100 countries' };
const continentKey = (continent) => continent.toLowerCase().replace(/_/g, '-');

const WORDS = {
  ...Object.fromEntries(
    Object.entries(COUNTRY_WORDS).map(([need, name]) => [
      `countries-${need}`,
      {
        name,
        short: need,
        description:
          need === '1'
            ? 'Your first country visited or lived in.'
            : `${need} countries visited or lived in. Antarctica and the poles count apart.`,
      },
    ]),
  ),
  ...Object.fromEntries(
    INHABITED_CONTINENTS.map((continent) => [
      `continent-${continentKey(continent)}`,
      { name: CONTINENT_LABELS[continent], description: `A first country in ${CONTINENT_LABELS[continent]}.` },
    ]),
  ),
  'countries-all': {
    name: 'All countries',
    short: 'All',
    description: 'Every country on the map visited or lived in. Antarctica and the poles count apart.',
  },
  'continents-all': { name: 'Six continents', short: '6', description: 'A country on each of the six continents people live on.' },
  antarctica: { name: 'Antarctica', description: 'Antarctica visited. The South Pole brings it with it.' },
  'north-pole': { name: 'North Pole', description: 'The geographic North Pole, at the top of the world.' },
  'south-pole': { name: 'South Pole', description: 'The geographic South Pole, in the middle of Antarctica.' },
  ...Object.fromEntries(
    Object.entries(REGIONS).map(([key, region]) => [
      `region-${key}`,
      {
        name: region.name.replace(/^The /, ''),
        description:
          `Every country in ${region.name.replace(/^The /, 'the ')}: ${listNames(region.codes, region.codes.length)}.` +
          (region.splitUkCodes
            ? ` On a map that shows the UK as its nations: ${listNames(region.splitUkCodes, region.splitUkCodes.length)}.`
            : ''),
      },
    ]),
  ),
  'landmarks-1': { name: 'First stamp', short: '1', description: 'A first landmark stamped: a photo of it confirmed on the map.' },
  'landmarks-10': { name: 'Ten stamps', short: '10', description: '10 landmarks stamped in the passport.' },
  'landmarks-50': { name: '50 stamps', short: '50', description: '50 landmarks stamped in the passport.' },
  'unesco-5': { name: 'Five World Heritage Sites', short: '5', description: '5 UNESCO World Heritage Sites stamped.' },
  'unesco-25': { name: '25 World Heritage Sites', short: '25', description: '25 UNESCO World Heritage Sites stamped.' },
  'unesco-50': { name: '50 World Heritage Sites', short: '50', description: '50 UNESCO World Heritage Sites stamped.' },
  'unesco-100': { name: '100 World Heritage Sites', short: '100', description: '100 UNESCO World Heritage Sites stamped.' },
  'unesco-250': { name: '250 World Heritage Sites', short: '250', description: '250 UNESCO World Heritage Sites stamped.' },
  'oneshots-wildlife-1': { name: 'First sighting', short: '1', description: 'A first animal ticked in Life’s One Shots.' },
  'oneshots-wildlife-10': { name: 'Ten animals', short: '10', description: '10 animals seen, ticked in Life’s One Shots.' },
  'oneshots-wildlife-25': { name: '25 animals', short: '25', description: '25 animals seen, ticked in Life’s One Shots.' },
  'oneshots-wildlife-50': { name: '50 animals', short: '50', description: '50 animals seen, ticked in Life’s One Shots.' },
  'oneshots-wonders-1': { name: 'First wonder', short: '1', description: 'A first of nature’s wonders seen: the northern lights, a volcano, a geyser…' },
  'oneshots-wonders-5': { name: 'Five wonders', short: '5', description: '5 of nature’s wonders seen.' },
  'oneshots-wonders-15': { name: '15 wonders', short: '15', description: '15 of nature’s wonders seen.' },
  'oneshots-journeys-1': { name: 'First great journey', short: '1', description: 'A first great journey or feat done: a famous train, a trek, a line on the globe…' },
  'oneshots-journeys-5': { name: 'Five journeys', short: '5', description: '5 great journeys and feats done.' },
  'oneshots-journeys-15': { name: '15 journeys', short: '15', description: '15 great journeys and feats done.' },
  'big-five': { name: 'The Big Five', short: '5', description: 'A lion, a leopard, an elephant, a Cape buffalo and a rhino, all seen.' },
  'capitals-5': { name: 'Five capitals', short: '5', description: '5 capital cities been to, ticked on the map.' },
  'capitals-25': { name: '25 capitals', short: '25', description: '25 capital cities been to, ticked on the map.' },
  'capitals-50': { name: '50 capitals', short: '50', description: '50 capital cities been to, ticked on the map.' },
  'capitals-100': { name: '100 capitals', short: '100', description: '100 capital cities been to, ticked on the map.' },
  // The bucket list (10 Dec 2026, the user's wish: "1st item done, half way, and completed"):
  // things ticked off, then half of the list (5 things at least) and all of it (a list of 10 or more)
  'bucket-1': { name: 'First thing done', short: '1', description: 'The first thing on the bucket list, ticked off.' },
  'bucket-5': { name: 'Five things done', short: '5', description: '5 things on the bucket list ticked off.' },
  'bucket-10': { name: 'Ten things done', short: '10', description: '10 things on the bucket list ticked off.' },
  'bucket-25': { name: '25 things done', short: '25', description: '25 things on the bucket list ticked off.' },
  'bucket-50': { name: '50 things done', short: '50', description: '50 things on the bucket list ticked off.' },
  'bucket-100': { name: '100 things done', short: '100', description: '100 things on the bucket list ticked off.' },
  'bucket-half': { name: 'Half way', short: '½', description: 'Half of the bucket list ticked off, and at least 5 things.' },
  'bucket-all': { name: 'All done', short: 'All', description: 'Everything on the bucket list ticked off, on a list of 10 things or more.' },
  'challenge-wins-1': { name: 'First win', short: '1', description: 'First place in a friends challenge, counting this map.' },
  'challenge-wins-3': { name: 'Three wins', short: '3', description: 'First place in 3 friends challenges, counting this map.' },
  'challenge-wins-10': { name: 'Ten wins', short: '10', description: 'First place in 10 friends challenges, counting this map.' },
  'challenge-wins-25': { name: '25 wins', short: '25', description: 'First place in 25 friends challenges, counting this map.' },
  'photos-100': { name: '100 photos', short: '100', description: '100 photos on the map.' },
  'photos-1000': { name: '1,000 photos', short: '1k', description: '1,000 photos on the map.' },
};

// A badge for each year with something on the bucket list ticked off (10 Dec 2026, the user's
// wish): keys `bucket-year-<year>`, the server's (utils/badges.js bucketYearKey)
const BUCKET_YEAR_KEY = /^bucket-year-(\d{4})$/;

/** The year in a year's badge key (`bucket-year-2019` -> 2019), or null for any other key. */
export function parseBucketYearKey(key) {
  const match = BUCKET_YEAR_KEY.exec(String(key));
  return match ? Number(match[1]) : null;
}

function bucketYearWords(key) {
  const year = parseBucketYearKey(key);
  if (!year) return null;
  return { name: `Done in ${year}`, short: String(year), description: `Something on the bucket list ticked off in ${year}.` };
}

// The badges whose words speak of the map's travels as the reader's own, worded for a visitor with
// the owner's name (2 Jan 2027, the browser test run's finding 38: "Riley’s first country visited
// or lived in"): one sentence, a name passed in, rather than a second set of words
const WHOSE_WORDS = {
  'countries-1': (whose) => `${yoursOr(whose)} first country visited or lived in.`,
};

/**
 * `{ name, description, short? }` for a badge key (`short`: the number on its sticker). `whose`
 * (utils/map/mapOwnerWords.js mapWhose): a visitor's, worded as the owner's; null, "your".
 */
export function badgeWords(key, { whose = null } = {}) {
  const words = WORDS[key] || collectionWords(key) || bucketYearWords(key) || { name: key.replace(/-/g, ' '), description: '' };
  const worded = WHOSE_WORDS[key];
  return worded && whose !== null && whose !== undefined ? { ...words, description: worded(whose) } : words;
}

/** The group's label ("Regions"). */
export const badgeGroupLabel = (group) => BADGE_GROUPS.find((g) => g.id === group)?.label || group;
