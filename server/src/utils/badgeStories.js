// The story behind a badge (27 Nov 2026, the user's wish: "click on an achieved badge and see a
// cool looking container with the badge and what they did to earn it"; docs/API.md "Badges and
// goals"): the things the badge counts, in the order they happened, up to as many as it needs,
// and the one that earned it. Pure: the service loads the facts (services/travel/badgeStories.js);
// the client words it. The mock keeps a copy (client/src/dev/mock/badgeStories.js).
import { BADGES, TRAVELLER_BADGE_GROUPS, badgeNeed, collectionTiers, everyCountryOn, parseBucketYearKey, parseCollectionKey, tripDay, travellerTripsInOrder } from './badges.js';
import { INHABITED_CONTINENTS, regionCodesOnMap } from './constants/regions.js';
import { BIG_FIVE, ONE_SHOT_BY_KEY } from './constants/oneShots.js';
import { earliestOf, passportPageOrder } from './passportOrder.js';
import { isSpecialPlace, withParentPlaces } from './specialPlaces.js';
import { countedCountryCodes } from './ukNations.js';
import { COUNTED_VISIT_STATUSES, toDateOnly } from './travelValidation.js';
import { capitalByKey, capitalCountKey, capitalPlace } from './capitals.js';
import { tickYear } from './bucketList.js';

const BADGE_BY_KEY = new Map(BADGES.map((badge) => [badge.key, badge]));
const ONE_SHOT_LIST = { oneShotsWildlife: 'WILDLIFE', oneShotsWonders: 'WONDERS', oneShotsJourneys: 'JOURNEYS' };

/**
 * What each measure's story is made of: `places` visited, passport `stamps`, Life's
 * `oneShots`, `capitals` ticked, the `bucket` list's ticks, or `photos` (a count, and the photo
 * that reached it).
 */
export const STORY_KINDS = Object.freeze({
  countries: 'places',
  allCountries: 'places',
  continent: 'places',
  inhabitedContinents: 'places',
  place: 'places',
  region: 'places',
  landmarks: 'stamps',
  unesco: 'stamps',
  collection: 'stamps',
  oneShotsWildlife: 'oneShots',
  oneShotsWonders: 'oneShots',
  oneShotsJourneys: 'oneShots',
  bigFive: 'oneShots',
  capitals: 'capitals',
  bucketDone: 'bucket',
  bucketHalf: 'bucket',
  bucketAll: 'bucket',
  bucketYear: 'bucket',
  photos: 'photos',
  challengeWins: 'challenges',
});

/**
 * The badge a key names, or null: a fixed one from BADGES, a country collection's tier as
 * `{ key, group: 'collections', measure: 'collection', place, tier }`, or a bucket list year's as
 * `{ key, group: 'bucket', measure: 'bucketYear', year, need: 1 }`. With `traveller`, only
 * the travel badges one person has (utils/badges.js TRAVELLER_BADGE_GROUPS).
 */
export function storyBadge(key, { traveller = false } = {}) {
  const collection = parseCollectionKey(key);
  const year = parseBucketYearKey(key);
  const badge =
    BADGE_BY_KEY.get(key) ??
    (collection ? { key, group: 'collections', measure: 'collection', ...collection } : null) ??
    (year ? { key, group: 'bucket', measure: 'bucketYear', year, need: 1 } : null);
  if (!badge) return null;
  return traveller && !TRAVELLER_BADGE_GROUPS.includes(badge.group) ? null : badge;
}

/**
 * The map's places visited or lived in, in the passport's order (utils/passportOrder.js): by
 * the first visit, the earlier of its first photo and its "First went" day, else the day it
 * was marked. `visits`: `[{ countryCode, status, firstVisitedOn, createdAt }]`; `firstPhotoAt`:
 * code -> Date. -> `[{ code, on }]`, `on` "YYYY-MM-DD" or null (undated).
 */
export function mapPlaces({ visits = [], firstPhotoAt = new Map() }) {
  const counted = new Map(visits.filter((v) => COUNTED_VISIT_STATUSES.includes(v.status)).map((v) => [v.countryCode, v]));
  const enteredOn = (code) => earliestOf(firstPhotoAt.get(code), counted.get(code)?.firstVisitedOn);
  return passportPageOrder([...counted.keys()], { enteredOn, markedAt: (code) => counted.get(code)?.createdAt ?? null }).map((code) => ({
    code,
    on: toDateOnly(enteredOn(code)),
  }));
}

/**
 * One traveller's places, from the completed trips they were on, in the order those trips
 * earn their badges (utils/badges.js travellerBadges): each place once, with the trip that
 * first took them there. `trips`: `[{ id, title, travellerIds, countryCodes, startDate, endDate }]`.
 * -> `[{ code, on, trip: { id, title } }]`
 */
export function travellerPlaces(trips, travellerId) {
  const seen = new Set();
  const places = [];
  for (const trip of travellerTripsInOrder(trips, travellerId)) {
    for (const code of withParentPlaces(trip.countryCodes)) {
      if (seen.has(code)) continue;
      seen.add(code);
      places.push({ code, on: tripDay(trip), trip: { id: trip.id, title: trip.title } });
    }
  }
  return places;
}

const timeOf = (value) => new Date(value).getTime();

/** The passport's stamps in the order stamped (on one day, by name), as a story's items. */
export const stampItems = (stamps) =>
  [...stamps]
    .sort((a, b) => a.firstShotAt - b.firstShotAt || a.name.localeCompare(b.name))
    .map((s) => ({ landmarkId: s.landmarkId, name: s.name, code: s.countryCode, isUnesco: s.isUnesco, on: toDateOnly(s.firstShotAt), ticked: s.ticked }));

/** Life's One Shots in the order seen: by the day seen, else the day ticked; then as ticked. */
export const oneShotItems = (ticks) =>
  [...ticks]
    .sort((a, b) => timeOf(a.seenOn ?? a.createdAt) - timeOf(b.seenOn ?? b.createdAt) || timeOf(a.createdAt) - timeOf(b.createdAt))
    .map((t) => ({ itemKey: t.itemKey, code: t.countryCode ?? null, on: toDateOnly(t.seenOn), datePrecision: t.datePrecision ?? null }));

/**
 * The capital cities in the order ticked, as a story's items: `ticks` `[{ capitalKey, createdAt }]`
 * in that order; each in its place on the map (a UK capital in its nation on a split map). A place
 * counts once (capitalCountKey, 26 Dec 2026): its first capital ticked stands for it.
 */
export function capitalItems(ticks, splitUk = false) {
  const counted = new Set();
  return ticks.flatMap((t) => {
    const capital = capitalByKey(t.capitalKey);
    if (!capital || counted.has(capitalCountKey(capital))) return [];
    counted.add(capitalCountKey(capital));
    return [{ key: capital.key, code: capitalPlace(capital, splitUk), on: toDateOnly(t.createdAt) }];
  });
}

/**
 * The bucket list's ticks in the order done, as a story's items: by the day done, else the day
 * ticked; then as ticked. `ticks`: `[{ bucketItemId, title, countryCode, happenedOn, datePrecision, hidden, createdAt }]`.
 * Without `includeHidden` (below editor) a hidden tick keeps only its title, which the list shows
 * anyway, and goes by the day ticked, so its day and place stay hidden, and so does its `year`
 * (the year it counts for, utils/bucketList.js tickYear: null there, so no year's badge lists it).
 */
export const bucketItems = (ticks, { includeHidden = true } = {}) => {
  const shown = ticks.map((t) => (t.hidden && !includeHidden ? { ...t, countryCode: null, happenedOn: null, datePrecision: null } : t));
  return shown
    .sort((a, b) => timeOf(a.happenedOn ?? a.createdAt) - timeOf(b.happenedOn ?? b.createdAt) || timeOf(a.createdAt) - timeOf(b.createdAt))
    .map((t) => ({
      itemId: t.bucketItemId,
      title: t.title,
      code: t.countryCode ?? null,
      on: toDateOnly(t.happenedOn),
      datePrecision: t.datePrecision ?? null,
      year: t.hidden && !includeHidden ? null : tickYear(t),
    }));
};

/** The places a badge counts, in order (`places` as mapPlaces or travellerPlaces gives them). */
function placeItems(badge, { places, splitUk, continentByCode }) {
  const countries = new Set(
    countedCountryCodes(
      places.map((p) => p.code).filter((code) => !isSpecialPlace(code)),
      splitUk
    )
  );
  const countryPlaces = places.filter((p) => countries.has(p.code));
  switch (badge.measure) {
    case 'countries':
      return countryPlaces;
    case 'allCountries': {
      const every = everyCountryOn(continentByCode, splitUk);
      return countryPlaces.filter((p) => every.has(p.code));
    }
    case 'continent':
      return countryPlaces.filter((p) => continentByCode.get(p.code) === badge.continent);
    case 'inhabitedContinents': {
      // The first country on each continent, the one that opened it
      const opened = new Set();
      return countryPlaces.flatMap((p) => {
        const continent = continentByCode.get(p.code);
        if (!INHABITED_CONTINENTS.includes(continent) || opened.has(continent)) return [];
        opened.add(continent);
        return [{ ...p, continent }];
      });
    }
    case 'place':
      return places.filter((p) => p.code === badge.code);
    case 'region': {
      const codes = new Set(regionCodesOnMap(badge.region, splitUk));
      return places.filter((p) => codes.has(p.code));
    }
    default:
      return [];
  }
}

/** The friends challenges won, oldest first: `[{ title, measure, on, memberCount }]`. */
export const challengeWinItems = (wins) =>
  wins.map((win) => ({ title: win.title, measure: win.measure, on: toDateOnly(win.endedOn), memberCount: win.memberCount }));

/** The stamps, Life's One Shots, capitals, bucket list ticks or challenges won a badge counts, in order. */
function otherItems(badge, { stamps, oneShots, capitals, bucket = [], challenges = [] }) {
  if (badge.measure === 'challengeWins') return challenges;
  // A year's badge: the things ticked off that year
  if (badge.measure === 'bucketYear') return bucket.filter((t) => t.year === badge.year);
  if (STORY_KINDS[badge.measure] === 'bucket') return bucket;
  switch (badge.measure) {
    case 'capitals':
      return capitals;
    case 'landmarks':
      return stamps;
    case 'unesco':
      return stamps.filter((s) => s.isUnesco);
    case 'collection':
      return stamps.filter((s) => s.code === badge.place);
    case 'bigFive':
      return oneShots.filter((t) => BIG_FIVE.includes(t.itemKey));
    default:
      return ONE_SHOT_LIST[badge.measure] ? oneShots.filter((t) => ONE_SHOT_BY_KEY.get(t.itemKey)?.list === ONE_SHOT_LIST[badge.measure]) : [];
  }
}

/**
 * A badge's story, or null for a key that names no badge (or a collection tier its place
 * doesn't have).
 * @param {string} key
 * @param {object} facts
 * @param {{ code, on, trip? }[]} facts.places the places visited or lived in, in order (mapPlaces, travellerPlaces)
 * @param {{ landmarkId, name, code, isUnesco, on, ticked }[]} facts.stamps the passport's, in the order stamped
 * @param {{ itemKey, code, on, datePrecision }[]} facts.oneShots ticked, in the order seen
 * @param {{ key, code, on }[]} facts.capitals ticked, in the order ticked (capitalItems)
 * @param {{ itemId, title, code, on, datePrecision, year }[]} facts.bucket the bucket list's ticks, in the order done (bucketItems)
 * @param {number} facts.bucketListSize how many things the bucket list has (half and all need it)
 * @param {{ title, measure, on, memberCount }[]} facts.challenges the friends challenges won, oldest first (challengeWinItems)
 * @param {number} facts.photos how many photos the map has
 * @param {object|null} facts.photo the photo that brought the count to the badge's need (the service finds it)
 * @param {boolean} facts.splitUk the map shows the UK as its nations
 * @param {Map<string, string>} facts.continentByCode
 * @param {Map<string, number>} facts.landmarkTotals place -> its landmarks (the collections)
 * @returns {{ key, group, measure, kind, need, have, items, earnedWith, photo?, continent?, region?, code?, place?, tier?, year? } | null}
 *   `items`: what counts, at most `need` of them (a bucket list year's: everything ticked off that year); `earnedWith`: the index of the one that
 *   earned the badge (the need-th), or null while there are fewer (an award is kept when a
 *   country comes off the map, and viewers never see hidden photos' stamps).
 */
export function badgeStory(
  key,
  {
    places = [],
    stamps = [],
    oneShots = [],
    capitals = [],
    bucket = [],
    challenges = [],
    bucketListSize = 0,
    photos = 0,
    photo = null,
    splitUk = false,
    continentByCode = new Map(),
    landmarkTotals = new Map(),
  } = {}
) {
  const badge = storyBadge(key);
  if (!badge) return null;
  const kind = STORY_KINDS[badge.measure];
  const need =
    badge.measure === 'collection'
      ? collectionTiers(landmarkTotals.get(badge.place) ?? 0).find((t) => t.tier === badge.tier)?.need
      : badgeNeed(badge, { splitUk, everyCountry: everyCountryOn(continentByCode, splitUk), bucketItems: bucketListSize });
  if (!need) return null;

  const all = kind === 'places' ? placeItems(badge, { places, splitUk, continentByCode }) : otherItems(badge, { stamps, oneShots, capitals, bucket, challenges });
  // What counts, at most as many as it needs; a year's badge lists everything ticked off that year
  const items = badge.measure === 'bucketYear' ? all : all.slice(0, need);
  const story = {
    key,
    group: badge.group,
    measure: badge.measure,
    kind,
    need,
    have: Math.min(kind === 'photos' ? photos : all.length, need),
    items,
    earnedWith: kind !== 'photos' && items.length >= need ? need - 1 : null,
  };
  if (kind === 'photos') story.photo = photos >= need ? photo : null;
  if (badge.continent) story.continent = badge.continent;
  if (badge.region) story.region = badge.region;
  if (badge.measure === 'place') story.code = badge.code;
  if (badge.measure === 'collection') Object.assign(story, { place: badge.place, tier: badge.tier });
  if (badge.measure === 'bucketYear') story.year = badge.year;
  return story;
}
