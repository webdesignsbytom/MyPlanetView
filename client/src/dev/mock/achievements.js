// Mock mode only. Badges and goals as the server counts, awards and checks them
// (docs/API.md, "Badges and goals"): server/src/utils/badges.js, utils/goals.js and
// services/travel/achievements.js, ported rule for rule. Progress is counted from the
// map's own data (visits, photos, confirmed landmark matches); only awards
// (db.badgeAwards) and goals (db.goals) are stored. Awards are never taken back.
import { COUNTRIES } from '@/utils/map/countries';
import { isSpecialPlace, withParentPlaces } from '@/utils/map/specialPlaces';
import { isRegion as isRegionPlace } from '@/utils/map/regionPlaces';
import { INHABITED_CONTINENTS, REGIONS, regionCodesOnMap } from '@/utils/constants/regions';
import { UK, UK_NATION_CODES, countedCountryCodes, isUkNation, placeOnMap } from '@/utils/map/ukNations';
import { GOAL_KINDS, GOAL_LIST_MAX, GOAL_REGIONS, GOAL_TARGET_MAX, GOAL_TITLE_MAX } from '@/utils/achievements/goals';
import { getDb } from './store';
import { LANDMARK_ROWS, countryExists, landmarkById } from './views';
import { shotAtOf } from './photoOrder';
import { oneShotCounts } from '@/utils/oneShots/oneShotRules';
import { capitalCounts } from '@/utils/map/capitalRules';
import { tickedCapitalKeys } from './capitals';
import { sanitizeText } from './moments';
import { bucketAllNeed, bucketHalfNeed, bucketYears } from '@/utils/bucketList/bucketRules';
import { parseBucketYearKey } from '@/utils/achievements/badges';

// The server's EVENT_MESSAGES
export const GOAL_MESSAGES = {
  notFound: "That goal doesn't exist, or it hasn't been shared with you.",
  invalid: "That goal isn't complete: check what it asks for.",
  full: 'A map can have up to 50 goals. Delete one to add another.',
};

const COUNTED_VISIT_STATUSES = ['VISITED', 'LIVED'];
const continentByCode = new Map(COUNTRIES.map((c) => [c.code, c.continent]));
const countriesByContinent = new Map();
for (const { code, continent } of COUNTRIES) {
  if (!continent) continue;
  if (!countriesByContinent.has(continent)) countriesByContinent.set(continent, []);
  countriesByContinent.get(continent).push(code);
}

// Badges (utils/badges.js)

const continentKey = (continent) => continent.toLowerCase().replace(/_/g, '-');

export const BADGES = Object.freeze([
  ...[1, 5, 10, 25, 50, 100].map((need) => ({ key: `countries-${need}`, group: 'countries', measure: 'countries', need })),
  // Every country on the map (17 Nov 2026, the user's wish): its `need` is the map's own
  // count, 226, or 229 on a map that shows the UK as its four nations (from continentByCode)
  { key: 'countries-all', group: 'countries', measure: 'allCountries', need: 1 },
  ...INHABITED_CONTINENTS.map((continent) => ({
    key: `continent-${continentKey(continent)}`,
    group: 'continents',
    measure: 'continent',
    continent,
    need: 1,
  })),
  { key: 'continents-all', group: 'continents', measure: 'inhabitedContinents', need: INHABITED_CONTINENTS.length },
  { key: 'antarctica', group: 'special', measure: 'place', code: 'AQ', need: 1 },
  { key: 'north-pole', group: 'special', measure: 'place', code: 'XN', need: 1 },
  { key: 'south-pole', group: 'special', measure: 'place', code: 'XS', need: 1 },
  ...Object.entries(REGIONS).map(([region, { codes }]) => ({ key: `region-${region}`, group: 'regions', measure: 'region', region, need: codes.length })),
  ...[1, 10, 50].map((need) => ({ key: `landmarks-${need}`, group: 'landmarks', measure: 'landmarks', need })),
  ...[5, 25, 50, 100, 250].map((need) => ({ key: `unesco-${need}`, group: 'landmarks', measure: 'unesco', need })),
  // Life's One Shots (24 Nov 2026): each list's ticks, and the Big Five
  ...[1, 10, 25, 50].map((need) => ({ key: `oneshots-wildlife-${need}`, group: 'oneShots', measure: 'oneShotsWildlife', need })),
  ...[1, 5, 15].map((need) => ({ key: `oneshots-wonders-${need}`, group: 'oneShots', measure: 'oneShotsWonders', need })),
  ...[1, 5, 15].map((need) => ({ key: `oneshots-journeys-${need}`, group: 'oneShots', measure: 'oneShotsJourneys', need })),
  { key: 'big-five', group: 'oneShots', measure: 'bigFive', need: 5 },
  // Capital cities ticked "been here" (10 Dec 2026, docs/API.md "Capital cities")
  ...[5, 25, 50, 100].map((need) => ({ key: `capitals-${need}`, group: 'capitals', measure: 'capitals', need })),
  ...[100, 1000].map((need) => ({ key: `photos-${need}`, group: 'photos', measure: 'photos', need })),
  // The bucket list (docs/API.md "Bucket list"; 10 Dec 2026): things ticked off, then half and
  // all of a list of at least 10 (their `need` follows the list). Listed only once the map has a list
  ...[1, 5, 10, 25, 50, 100].map((need) => ({ key: `bucket-${need}`, group: 'bucket', measure: 'bucketDone', need })),
  { key: 'bucket-half', group: 'bucket', measure: 'bucketHalf', need: 1 },
  { key: 'bucket-all', group: 'bucket', measure: 'bucketAll', need: 1 },
  // Friends challenges won (docs/JOBS.md job 23); listed once the map has counted in a finished one
  ...[1, 3, 10, 25].map((need) => ({ key: `challenge-wins-${need}`, group: 'challenges', measure: 'challengeWins', need })),
]);

// A badge for each year with something on the bucket list ticked off (the server's
// bucketYearProgress; 10 Dec 2026): the years with a tick, and those awarded already
export function bucketYearProgress({ years = [], keep = [] }) {
  const ticked = new Set(years);
  return [...new Set([...years, ...keep])]
    .sort((a, b) => a - b)
    .map((year) => ({ key: `bucket-year-${year}`, group: 'bucket', year, have: ticked.has(year) ? 1 : 0, need: 1, earned: ticked.has(year) }));
}

// Country collections (the server's collectionTiers, collectionProgress and helpers/landmarks.js;
// 24 Nov 2026): bronze, silver and gold for a quarter, half and all of a place's landmarks
// stamped, a UK landmark in its nation on a map that splits the UK
const COLLECTION_TIERS = [
  { tier: 'bronze', share: 0.25 },
  { tier: 'silver', share: 0.5 },
  { tier: 'gold', share: 1 },
];
export const collectionKey = (place, tier) => `collect-${place}-${tier}`;
const COLLECTION_KEY = /^collect-([A-Z]{2})-(bronze|silver|gold)$/;
export function parseCollectionKey(key) {
  const match = COLLECTION_KEY.exec(String(key));
  return match ? { place: match[1], tier: match[2] } : null;
}

export function collectionTiers(total) {
  if (!Number.isInteger(total) || total < 1) return [];
  const tiers = COLLECTION_TIERS.map(({ tier, share }) => ({ tier, need: Math.max(1, Math.ceil(total * share)) }));
  return tiers.filter((tier, index) => index === tiers.length - 1 || tier.need < tiers[index + 1].need);
}

// A landmark's place on a map (the server's landmarkPlace): a UK landmark's nation when it splits the UK
const landmarkPlaceOf = (landmark, splitUk) => (splitUk && landmark.countryCode === UK && landmark.nation ? landmark.nation : landmark.countryCode);

let totalsCache = null;
export function landmarkTotals(splitUk) {
  if (!totalsCache) {
    const count = (split) => {
      const totals = new Map();
      for (const row of LANDMARK_ROWS) {
        const place = landmarkPlaceOf(row, split);
        totals.set(place, (totals.get(place) || 0) + 1);
      }
      return totals;
    };
    const whole = count(false);
    const split = count(true);
    if (whole.has(UK)) split.set(UK, whole.get(UK));
    totalsCache = { whole, split };
  }
  return splitUk ? totalsCache.split : totalsCache.whole;
}

export function collectionProgress({ stamps = [], totals = new Map(), keep = [] }) {
  const stamped = new Map();
  for (const stamp of stamps) stamped.set(stamp.countryCode, (stamped.get(stamp.countryCode) || 0) + 1);
  const places = [...new Set([...stamped.keys(), ...keep])].filter((place) => totals.get(place) > 0).sort();
  return places.flatMap((place) => {
    const have = stamped.get(place) || 0;
    return collectionTiers(totals.get(place)).map(({ tier, need }) => ({
      key: collectionKey(place, tier),
      group: 'collections',
      place,
      tier,
      have: Math.min(have, need),
      need,
      earned: have >= need,
    }));
  });
}

// `splitUk`: the map shows the UK as its four nations (they count one each; a region holds them).
// `keepPlaces`: places with a collection tier awarded already (still listed); `keepYears` the same
// for a bucket list year's badge
export function badgeProgress({
  visited = new Set(),
  stamps = [],
  photos = 0,
  splitUk = false,
  keepPlaces = [],
  oneShots = [],
  capitals = [],
  bucket = { items: 0, done: 0 },
  keepYears = [],
  challenges = { wins: [] },
}) {
  const countries = countedCountryCodes(
    [...visited].filter((code) => !isSpecialPlace(code)),
    splitUk,
  );
  // Every country this map shows (the UK's nations instead of the UK on a split map)
  const everyCountry = new Set(
    countedCountryCodes(
      [...continentByCode.keys()].filter((code) => !isSpecialPlace(code)),
      splitUk,
    ),
  );
  const continents = new Set(countries.map((code) => continentByCode.get(code)).filter(Boolean));
  const ticked = oneShotCounts(oneShots);
  const counts = {
    oneShotsWildlife: ticked.WILDLIFE,
    oneShotsWonders: ticked.WONDERS,
    oneShotsJourneys: ticked.JOURNEYS,
    bigFive: ticked.bigFive,
    capitals: capitalCounts(capitals).capitals,
    bucketDone: bucket.done,
    bucketHalf: bucket.done,
    bucketAll: bucket.done,
    countries: countries.length,
    inhabitedContinents: INHABITED_CONTINENTS.filter((c) => continents.has(c)).length,
    landmarks: stamps.length,
    unesco: stamps.filter((stamp) => stamp.isUnesco).length,
    photos,
    allCountries: countries.filter((code) => everyCountry.has(code)).length,
    challengeWins: challenges.wins?.length ?? 0,
  };
  const haveFor = (badge) => {
    if (badge.measure === 'continent') return continents.has(badge.continent) ? 1 : 0;
    if (badge.measure === 'place') return visited.has(badge.code) ? 1 : 0;
    if (badge.measure === 'region') return regionCodesOnMap(badge.region, splitUk).filter((code) => visited.has(code)).length;
    return counts[badge.measure];
  };
  const needFor = (badge) => {
    if (badge.measure === 'region') return regionCodesOnMap(badge.region, splitUk).length;
    // Never 0 (no country table to hand): nothing is earned for an empty list
    if (badge.measure === 'allCountries') return Math.max(everyCountry.size, 1);
    // Half and all of the bucket list: of its items now, on a list of at least 10
    if (badge.measure === 'bucketHalf') return bucketHalfNeed(bucket.items);
    if (badge.measure === 'bucketAll') return bucketAllNeed(bucket.items);
    return badge.need;
  };
  // The stamps by their place on this map (a UK landmark's nation on a split map)
  const placed = stamps.map((stamp) => {
    const landmark = landmarkById(stamp.landmarkId);
    return { countryCode: landmark ? landmarkPlaceOf(landmark, splitUk) : stamp.countryCode };
  });
  return [
    ...BADGES.map((badge) => {
      const have = haveFor(badge);
      const need = needFor(badge);
      return { key: badge.key, group: badge.group, have: Math.min(have, need), need, earned: have >= need };
    }),
    ...bucketYearProgress({ years: bucket.years ?? [], keep: keepYears }),
    ...collectionProgress({ stamps: placed, totals: landmarkTotals(splitUk), keep: keepPlaces }),
  ];
}

// Goals (utils/goals.js)

const DATE_ONLY = /^(\d{4})-(\d{2})-(\d{2})$/;
const DEADLINE_RANGE = { min: Date.UTC(1900, 0, 1), max: Date.UTC(2200, 0, 1) };
const isCountryCode = (value) => typeof value === 'string' && /^[A-Z]{2}$/.test(value);

// As the server's parseDateOnly: missing -> undefined, null or "" -> null, else a real day
function parseDateOnly(input) {
  if (input === undefined) return { ok: true, value: undefined };
  if (input === null || input === '') return { ok: true, value: null };
  const match = typeof input === 'string' ? DATE_ONLY.exec(input) : null;
  if (!match) return { ok: false };
  const [, y, m, d] = match.map(Number);
  const date = new Date(Date.UTC(y, m - 1, d));
  if (date.getUTCFullYear() !== y || date.getUTCMonth() !== m - 1 || date.getUTCDate() !== d) return { ok: false };
  return { ok: true, value: date };
}

/** A new goal (`existing` absent) or a change to one. -> `{ ok: true, data }` or `{ ok: false }` */
export function parseGoalInput(body, { existing = null } = {}) {
  if (!body || typeof body !== 'object') return { ok: false };
  const kind = existing ? existing.kind : body.kind;
  if (!GOAL_KINDS.includes(kind)) return { ok: false };
  if (existing && body.kind !== undefined && body.kind !== existing.kind) return { ok: false };
  const data = existing ? {} : { kind };

  if (body.title !== undefined) {
    if (body.title !== null && typeof body.title !== 'string') return { ok: false };
    data.title = sanitizeText(body.title, GOAL_TITLE_MAX) || null;
  }

  if (body.deadline !== undefined) {
    const deadline = parseDateOnly(body.deadline);
    if (!deadline.ok) return { ok: false };
    const time = deadline.value?.getTime();
    if (deadline.value && (time < DEADLINE_RANGE.min || time > DEADLINE_RANGE.max)) return { ok: false };
    // Stored as the day itself ("YYYY-MM-DD"), as the API answers it
    data.deadline = deadline.value ? deadline.value.toISOString().slice(0, 10) : null;
  }

  if (kind === 'COUNTRY_COUNT' || kind === 'LANDMARK_COUNT') {
    if (body.countryCodes !== undefined || body.region !== undefined) return { ok: false };
    if (body.target !== undefined || !existing) {
      if (!Number.isInteger(body.target) || body.target < 1 || body.target > GOAL_TARGET_MAX[kind]) return { ok: false };
      data.target = body.target;
    }
  }
  if (kind === 'COUNTRY_LIST') {
    if (body.target !== undefined || body.region !== undefined) return { ok: false };
    if (body.countryCodes !== undefined || !existing) {
      const codes = body.countryCodes;
      if (!Array.isArray(codes) || !codes.length || codes.length > GOAL_LIST_MAX) return { ok: false };
      if (new Set(codes).size !== codes.length) return { ok: false };
      if (!codes.every((code) => isCountryCode(code) && countryExists(code))) return { ok: false };
      data.countryCodes = [...codes];
    }
  }
  if (kind === 'REGION') {
    if (body.target !== undefined || body.countryCodes !== undefined) return { ok: false };
    if (body.region !== undefined || !existing) {
      if (!GOAL_REGIONS.includes(body.region)) return { ok: false };
      data.region = body.region;
    }
  }
  return { ok: true, data };
}

/** Does a change ask for something else (so an achieved goal has to be met again)? */
export const changesWhatsAsked = (data) => ['target', 'countryCodes', 'region', 'deadline'].some((field) => data[field] !== undefined);

function regionCodes(region, splitUk = false) {
  if (REGIONS[region]) return regionCodesOnMap(region, splitUk);
  return (countriesByContinent.get(region) ?? []).filter(
    (code) => !isSpecialPlace(code) && !isRegionPlace(code) && (splitUk ? code !== UK : !isUkNation(code)),
  );
}

// The end of a deadline's day, UTC
const endOfDay = (day) => new Date(new Date(`${day}T00:00:00.000Z`).getTime() + 24 * 60 * 60 * 1000 - 1);

export function goalProgress(goal, facts, now = new Date()) {
  const deadline = goal.deadline ? endOfDay(goal.deadline) : null;
  const splitUk = Boolean(facts.splitUk);
  // With a deadline: a photo taken by then, or the visit's own date (its "First went" day,
  // else when it was marked), as the server (19 Nov 2026, the user's decision)
  const firstVisitAt = facts.firstVisitAt ?? new Map();
  const byDeadline = (date) => Boolean(date) && date.getTime() <= deadline.getTime();
  const placeDone = (code) => {
    if (!deadline) return facts.visited.has(code);
    return byDeadline(facts.firstPhotoAt.get(code)) || (facts.visited.has(code) && byDeadline(firstVisitAt.get(code)));
  };
  // A goal naming the UK is met by any nation on a map that splits it; one naming a nation by
  // the UK on a map that doesn't
  const countryDone = (code) => {
    const place = placeOnMap(code, splitUk);
    return placeDone(place) || (splitUk && place === UK && UK_NATION_CODES.some(placeDone));
  };

  let have;
  let need;
  let done;
  if (goal.kind === 'COUNTRY_COUNT') {
    const codes = deadline ? [...new Set([...facts.firstPhotoAt.keys(), ...facts.visited])] : [...facts.visited];
    have = countedCountryCodes(
      codes.filter((code) => !isSpecialPlace(code) && placeDone(code)),
      splitUk,
    ).length;
    need = goal.target;
  } else if (goal.kind === 'LANDMARK_COUNT') {
    have = facts.stamps.filter((stamp) => !deadline || stamp.firstShotAt.getTime() <= deadline.getTime()).length;
    need = goal.target;
  } else {
    const codes = goal.kind === 'COUNTRY_LIST' ? goal.countryCodes : regionCodes(goal.region, splitUk);
    done = codes.filter(countryDone);
    have = done.length;
    need = codes.length;
  }
  const met = need > 0 && have >= need;
  const missed = !met && Boolean(deadline) && now.getTime() > deadline.getTime();
  return { have: Math.min(have, need), need, met, missed, ...(done ? { done } : {}) };
}

// The map's facts (services/travel/achievements.js loadMapFacts), as the caller may see
// them: `includeHidden` for the owner and editors (who also award)

/**
 * Each stamped landmark on a map, with its earliest confirmed photo's shotAt (domain/passport.js
 * findStamps), and each landmark ticked "been here" with no such photo, dated by its tick
 * (23 Nov 2026: a tick stamps the passport too).
 */
function findStamps(mapId, mapPhotos) {
  const photoById = new Map(mapPhotos.map((p) => [p.id, p]));
  const byLandmark = new Map();
  for (const match of getDb().photoLandmarks) {
    const photo = photoById.get(match.photoId);
    if (!match.confirmed || !photo) continue;
    const landmark = landmarkById(match.landmarkId);
    if (!landmark) continue;
    const shot = new Date(photo.shotAt ?? shotAtOf(photo));
    const seen = byLandmark.get(landmark.id);
    if (!seen || shot < seen.firstShotAt) {
      byLandmark.set(landmark.id, { landmarkId: landmark.id, countryCode: landmark.countryCode, isUnesco: Boolean(landmark.isUnesco), firstShotAt: shot });
    }
  }
  for (const tick of getDb().landmarkVisits || []) {
    if (tick.mapId !== mapId || byLandmark.has(tick.landmarkId)) continue;
    const landmark = landmarkById(tick.landmarkId);
    if (!landmark) continue;
    byLandmark.set(landmark.id, { landmarkId: landmark.id, countryCode: landmark.countryCode, isUnesco: Boolean(landmark.isUnesco), firstShotAt: new Date(tick.createdAt) });
  }
  return [...byLandmark.values()];
}

/** The map's bucket list, `{ items, done }` (the server's countBucketList). */
export function bucketCounts(mapId) {
  const db = getDb();
  return {
    items: (db.bucketItems || []).filter((item) => item.mapId === mapId).length,
    done: db.moments.filter((m) => m.mapId === mapId && m.bucketItemId).length,
  };
}

export function loadMapFacts(mapId, { includeHidden }) {
  const db = getDb();
  const counted = db.visits.filter((v) => v.mapId === mapId && COUNTED_VISIT_STATUSES.includes(v.status));
  const visited = new Set(counted.map((v) => v.countryCode));
  // Each visited country's date: its "First went" day, else when it was marked (the mock's
  // visits don't keep that: now, as for one just marked)
  const now = new Date();
  const firstVisitAt = new Map(counted.map((v) => [v.countryCode, v.firstVisitedOn ? new Date(v.firstVisitedOn) : v.createdAt ? new Date(v.createdAt) : now]));
  const photos = db.photos.filter((p) => p.mapId === mapId && (includeHidden || !p.hidden));
  // Each country's earliest photo (when it was taken)
  const firstPhotoAt = new Map();
  for (const photo of photos) {
    if (!photo.countryCode) continue;
    const shot = new Date(photo.shotAt ?? shotAtOf(photo));
    const seen = firstPhotoAt.get(photo.countryCode);
    if (!seen || shot < seen) firstPhotoAt.set(photo.countryCode, shot);
  }
  const splitUk = Boolean(db.maps.find((m) => m.id === mapId)?.splitUk);
  // Life's One Shots ticked (their keys): the badges count them
  const oneShots = (db.oneShots || []).filter((t) => t.mapId === mapId).map((t) => t.itemKey);
  // The capital cities ticked (their keys): the badges count them
  const capitals = tickedCapitalKeys(mapId);
  // The bucket list: its items and those ticked off (a hidden tick counts: the list isn't hidden),
  // and the years with a tick (a hidden one's only for editors)
  const ticks = db.moments.filter((m) => m.mapId === mapId && m.bucketItemId);
  const bucket = { ...bucketCounts(mapId), years: bucketYears(ticks, { includeHidden }) };
  // Friends challenges won on the map, oldest first, and whether it counted in a finished one
  // (the server's findChallengeWins; docs/JOBS.md job 23)
  const results = (db.challengeResults || []).filter((r) => r.mapId === mapId);
  const challenges = {
    wins: results
      .filter((r) => r.medal === 'GOLD')
      .sort((a, b) => String(a.endedOn).localeCompare(String(b.endedOn)))
      .map((r) => ({ title: r.title, measure: r.measure, endedOn: r.endedOn, memberCount: r.memberCount })),
    results: results.length > 0,
  };
  return { visited, firstVisitAt, firstPhotoAt, stamps: findStamps(mapId, photos), photos: photos.length, splitUk, oneShots, capitals, bucket, challenges };
}

/**
 * The map's badges. With `award` (the owner or an editor), badges now earned are stored
 * first (counted from everything, hidden photos too) and listed in `newlyEarned`.
 */
export function mapBadges(mapId, { award }) {
  const db = getDb();
  const awards = db.badgeAwards.filter((a) => a.mapId === mapId);
  const keepPlaces = [...new Set(awards.map((a) => parseCollectionKey(a.badgeKey)?.place).filter(Boolean))];
  const keepYears = awards.map((a) => parseBucketYearKey(a.badgeKey)).filter(Boolean);
  const facts = loadMapFacts(mapId, { includeHidden: award });
  const progress = badgeProgress({ ...facts, keepPlaces, keepYears });
  const earnedAt = new Map(awards.map((a) => [a.badgeKey, a.earnedAt]));
  let newlyEarned = [];
  if (award) {
    newlyEarned = progress.filter((b) => b.earned && !earnedAt.has(b.key)).map((b) => b.key);
    const now = new Date().toISOString();
    for (const badgeKey of newlyEarned) {
      db.badgeAwards.push({ mapId, badgeKey, earnedAt: now });
      earnedAt.set(badgeKey, now);
    }
  }
  // The bucket list's badges show once the map has a list (or one was earned on it before)
  // and the challenges' once it has counted in a finished friends challenge
  const shown = progress.filter(
    (b) => (b.group !== 'bucket' || facts.bucket.items > 0 || earnedAt.has(b.key)) && (b.group !== 'challenges' || facts.challenges.results || earnedAt.has(b.key)),
  );
  return {
    badges: shown.map((b) => ({
      key: b.key,
      group: b.group,
      // A country collection's place and tier; a bucket list year's year
      ...(b.place ? { place: b.place, tier: b.tier } : {}),
      ...(b.year ? { year: b.year } : {}),
      // An award stays even if the map later has less (a country unmarked)
      have: earnedAt.has(b.key) ? b.need : b.have,
      need: b.need,
      earnedAt: earnedAt.get(b.key) ?? null,
    })),
    newlyEarned,
    travellers: travellersWithBadges(mapId),
  };
}

// Per traveller (the server's utils/badges.js travellerBadges): the travel badges only, from
// the completed trips each person was on, each dated by the trip that earned it
const TRAVELLER_BADGE_GROUPS = ['countries', 'continents', 'special', 'regions'];
const tripDay = (trip) => trip.endDate ?? trip.startDate ?? null;

function travellerBadges(trips, travellerId, splitUk = false) {
  const own = trips
    .filter((trip) => trip.travellerIds.includes(travellerId))
    .sort((a, b) => {
      const [x, y] = [tripDay(a), tripDay(b)];
      if (x && y) return x < y ? -1 : x > y ? 1 : 0;
      return x ? -1 : y ? 1 : 0;
    });
  const visited = new Set();
  const earnedOn = new Map();
  for (const trip of own) {
    for (const code of withParentPlaces(trip.countryCodes)) visited.add(code);
    for (const badge of badgeProgress({ visited, splitUk })) {
      if (badge.earned && TRAVELLER_BADGE_GROUPS.includes(badge.group) && !earnedOn.has(badge.key)) earnedOn.set(badge.key, tripDay(trip));
    }
  }
  return badgeProgress({ visited, splitUk })
    .filter((badge) => TRAVELLER_BADGE_GROUPS.includes(badge.group))
    .map((b) => ({ key: b.key, group: b.group, have: b.have, need: b.need, earnedOn: b.earned ? earnedOn.get(b.key) ?? null : null, earned: b.earned }));
}

// The map's people, each with their travel badges (mapBadges' `travellers`; badgeStories.js too)
export function travellersWithBadges(mapId) {
  const db = getDb();
  const splitUk = Boolean(db.maps.find((m) => m.id === mapId)?.splitUk);
  const trips = db.trips
    .filter((trip) => trip.mapId === mapId && trip.status === 'COMPLETED')
    .map((trip) => ({
      travellerIds: trip.travellerIds || [],
      countryCodes: db.stops.filter((stop) => stop.tripId === trip.id).map((stop) => stop.countryCode),
      startDate: trip.startDate ?? null,
      endDate: trip.endDate ?? null,
    }));
  return db.travellers
    .filter((t) => t.mapId === mapId)
    .sort((a, b) => (a.position ?? 0) - (b.position ?? 0))
    .map((t) => ({ id: t.id, name: t.name, badges: travellerBadges(trips, t.id, splitUk) }));
}

/** A goal as sent: its fields plus progress. */
export const goalView = (goal, progress) => ({
  id: goal.id,
  kind: goal.kind,
  title: goal.title,
  target: goal.target,
  countryCodes: goal.countryCodes,
  region: goal.region,
  deadline: goal.deadline,
  achievedAt: goal.achievedAt,
  createdAt: goal.createdAt,
  progress,
});

const byCreated = (a, b) => String(a.createdAt).localeCompare(String(b.createdAt)) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);

/** The map's goals, oldest first. With `award`, goals met for the first time are marked achieved. */
export function mapGoals(mapId, { award }) {
  const goals = getDb().goals.filter((g) => g.mapId === mapId).sort(byCreated);
  if (!goals.length) return { goals: [], newlyAchieved: [] };
  const facts = loadMapFacts(mapId, { includeHidden: award });
  const now = new Date();
  const withProgress = goals.map((goal) => ({ goal, progress: goalProgress(goal, facts, now) }));
  const newlyAchieved = award ? withProgress.filter(({ goal, progress }) => progress.met && !goal.achievedAt).map(({ goal }) => goal.id) : [];
  for (const { goal } of withProgress) if (newlyAchieved.includes(goal.id)) goal.achievedAt = now.toISOString();
  return { goals: withProgress.map(({ goal, progress }) => goalView(goal, progress)), newlyAchieved };
}

/** One goal's progress (after a create or a change); met for the first time, it's achieved now. */
export function oneGoalView(goal) {
  const now = new Date();
  const progress = goalProgress(goal, loadMapFacts(goal.mapId, { includeHidden: true }), now);
  if (progress.met && !goal.achievedAt) goal.achievedAt = now.toISOString();
  return goalView(goal, progress);
}

/**
 * The awards the demo data has already earned, given quietly (no "new badge" pop-up on
 * the first visit): every badge earned on every map, and every goal already met, dated
 * `when`. For the seed, and stores saved before badges and goals.
 */
export function awardQuietly(db, when) {
  db.badgeAwards ||= [];
  db.goals ||= [];
  for (const map of db.maps) {
    const facts = loadMapFacts(map.id, { includeHidden: true });
    const earned = new Set(db.badgeAwards.filter((a) => a.mapId === map.id).map((a) => a.badgeKey));
    for (const badge of badgeProgress(facts)) {
      if (badge.earned && !earned.has(badge.key)) db.badgeAwards.push({ mapId: map.id, badgeKey: badge.key, earnedAt: when });
    }
    for (const goal of db.goals.filter((g) => g.mapId === map.id && !g.achievedAt)) {
      if (goalProgress(goal, facts).met) goal.achievedAt = when;
    }
  }
}
