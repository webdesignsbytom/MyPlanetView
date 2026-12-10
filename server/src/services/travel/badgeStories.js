// The story behind a badge (docs/API.md "Badges and goals"; the rules in utils/badgeStories.js):
// the map's facts as its badges count them (loadMapFacts, as the caller may see them), shaped
// into the things each badge counts, in the order they happened.
import { STORY_KINDS, badgeStory, bucketItems, capitalItems, mapPlaces, oneShotItems, stampItems, storyBadge, travellerPlaces } from '../../utils/badgeStories.js';
import { findBucketTicks } from '../../domain/bucketList.js';
import { toDateOnly } from '../../utils/travelValidation.js';
import { travellerBadges } from '../../utils/badges.js';
import { signPhotoUrl } from '../s3/mediaService.js';
import { loadMapFacts } from './achievements.js';
import { findBadgeAwards, findCompletedTripsForTravellers } from '../../domain/achievements.js';
import { findMapSplitUk, findMapTravellers, findNthPhoto } from '../../domain/maps.js';
import { findOneShotDates } from '../../domain/oneShots.js';
import { findCapitalTicks } from '../../domain/capitalVisits.js';
import { findThemesEnteredByMap } from '../../domain/themes.js';
import { findThumbKeys } from '../../domain/passport.js';
import { continentsByCode } from '../../controllers/helpers/countries.js';
import { landmarkTotals } from '../../controllers/helpers/landmarks.js';

/** The photo that reached a photo badge's count, with its thumbnail (none for a video). */
async function photoItem(mapId, need, includeHidden) {
  const photo = await findNthPhoto(mapId, need, { includeHidden });
  if (!photo) return null;
  const thumbs = await findThumbKeys([photo.id]);
  return {
    id: photo.id,
    video: photo.kind === 'VIDEO',
    code: photo.countryCode ?? null,
    addedOn: toDateOnly(photo.createdAt),
    takenOn: toDateOnly(photo.takenAt),
    thumbUrl: thumbs.has(photo.id) ? await signPhotoUrl(thumbs.get(photo.id)) : null,
  };
}

// What badges' stories need beyond the map's facts (`badges`: storyBadge's), each read once
// however many badges ask for it: the One Shots seen, the themes entered, the photo that brought
// each photo badge's count to its need, the places' landmark totals (the collections), the
// capitals ticked
async function storyExtras(mapId, badges, facts, { includeHidden }) {
  const kinds = new Set(badges.map((badge) => STORY_KINDS[badge.measure]));
  const photoNeeds = [
    ...new Set(badges.filter((badge) => STORY_KINDS[badge.measure] === 'photos' && facts.photos >= badge.need).map((badge) => badge.need)),
  ];
  const [oneShots, themes, photos, totals, capitals, bucket] = await Promise.all([
    kinds.has('oneShots') ? findOneShotDates(mapId).then(oneShotItems) : [],
    kinds.has('themes')
      ? findThemesEnteredByMap(mapId, { includeHidden }).then((rows) =>
          rows.map((t) => ({ title: t.title, month: toDateOnly(t.month), on: toDateOnly(t.firstEnteredAt) }))
        )
      : [],
    Promise.all(photoNeeds.map(async (need) => [need, await photoItem(mapId, need, includeHidden)])).then((pairs) => new Map(pairs)),
    badges.some((badge) => badge.measure === 'collection') ? landmarkTotals(facts.splitUk) : new Map(),
    kinds.has('capitals') ? findCapitalTicks(mapId).then((ticks) => capitalItems(ticks, facts.splitUk)) : [],
    kinds.has('bucket') ? findBucketTicks(mapId).then((ticks) => bucketItems(ticks, { includeHidden })) : [],
  ]);
  return { oneShots, themes, photos, totals, capitals, bucket };
}

// A badge's story from the map's facts and storyExtras (null for one its place doesn't have)
function storyFrom(key, badge, facts, extras) {
  const kind = STORY_KINDS[badge.measure];
  return badgeStory(key, {
    places: kind === 'places' ? mapPlaces(facts) : [],
    stamps: kind === 'stamps' ? stampItems(facts.stamps) : [],
    oneShots: extras.oneShots,
    capitals: extras.capitals,
    bucket: extras.bucket,
    bucketListSize: facts.bucket?.items ?? 0,
    themes: extras.themes,
    photos: facts.photos,
    photo: kind === 'photos' ? (extras.photos.get(badge.need) ?? null) : null,
    splitUk: facts.splitUk,
    continentByCode: facts.continentByCode,
    landmarkTotals: extras.totals,
  });
}

// The stamp that earned each stamp badge shows its photo, as in the passport (a tick has none):
// every one's thumbnail read and signed together
async function addEarnedThumbs(stories, facts) {
  const earned = stories.filter((story) => story.kind === 'stamps' && story.earnedWith !== null).map((story) => story.items[story.earnedWith]);
  if (!earned.length) return;
  const photoOf = new Map(facts.stamps.map((stamp) => [stamp.landmarkId, stamp.photoId ?? null]));
  const ids = [...new Set(earned.map((item) => photoOf.get(item.landmarkId)).filter(Boolean))];
  const thumbs = ids.length ? await findThumbKeys(ids) : new Map();
  const urls = new Map(await Promise.all([...thumbs].map(async ([id, key]) => [id, await signPhotoUrl(key)])));
  for (const item of earned) item.thumbUrl = urls.get(photoOf.get(item.landmarkId)) ?? null;
}

/**
 * A badge's story on a map (utils/badgeStories.js badgeStory), counted as the caller may see the
 * map (`includeHidden` for the owner and editors). With `travellerId`, one traveller's travel
 * badge, from the completed trips they were on, each place with the trip that took them there.
 * -> `{ story }`, `{ badgeNotFound: true }` or `{ travellerNotFound: true }`
 */
export async function mapBadgeStory(mapId, key, { includeHidden, travellerId = null }) {
  const badge = storyBadge(key, { traveller: Boolean(travellerId) });
  if (!badge) return { badgeNotFound: true };

  if (travellerId) {
    const [people, trips, continentByCode, splitUk] = await Promise.all([
      findMapTravellers(mapId),
      findCompletedTripsForTravellers(mapId),
      continentsByCode(),
      findMapSplitUk(mapId),
    ]);
    if (!people.some((person) => person.id === travellerId)) return { travellerNotFound: true };
    const story = badgeStory(key, { places: travellerPlaces(trips, travellerId), continentByCode, splitUk });
    return story ? { story } : { badgeNotFound: true };
  }

  const facts = await loadMapFacts(mapId, { includeHidden });
  const story = storyFrom(key, badge, facts, await storyExtras(mapId, [badge], facts, { includeHidden }));
  if (!story) return { badgeNotFound: true };
  await addEarnedThumbs([story], facts);
  return { story };
}

/**
 * Every earned badge's story at once (8 Dec 2026, the user's wish: a badge's card should open
 * with no wait, its story loaded behind the map's loading screen and kept): each badge awarded on
 * the map, and each traveller's travel badges earned on their trips (as `GET …/badges` gives them),
 * every story as mapBadgeStory tells it, from one read of the map's facts. A badge award its place
 * no longer has a story for is left out.
 * -> `{ stories: { [badgeKey]: story }, travellers: { [travellerId]: { [badgeKey]: story } } }`
 */
export async function mapBadgeStories(mapId, { includeHidden }) {
  const [facts, awards, people, trips] = await Promise.all([
    loadMapFacts(mapId, { includeHidden }),
    findBadgeAwards(mapId),
    findMapTravellers(mapId),
    findCompletedTripsForTravellers(mapId),
  ]);
  const earned = awards.map((award) => [award.badgeKey, storyBadge(award.badgeKey)]).filter(([, badge]) => badge);
  const extras = await storyExtras(
    mapId,
    earned.map(([, badge]) => badge),
    facts,
    { includeHidden }
  );
  const stories = {};
  for (const [key, badge] of earned) {
    const story = storyFrom(key, badge, facts, extras);
    if (story) stories[key] = story;
  }
  await addEarnedThumbs(Object.values(stories), facts);

  const travellers = {};
  const { continentByCode, splitUk } = facts;
  for (const person of people) {
    const theirs = {};
    for (const badge of travellerBadges({ trips, travellerId: person.id, continentByCode, splitUk })) {
      if (!badge.earned) continue;
      const story = badgeStory(badge.key, { places: travellerPlaces(trips, person.id), continentByCode, splitUk });
      if (story) theirs[badge.key] = story;
    }
    if (Object.keys(theirs).length) travellers[person.id] = theirs;
  }
  return { stories, travellers };
}
