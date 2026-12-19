// The heavy traveller (15 Dec 2026, the user's wish): traveller@gmail.com, a First Class
// account (seed/users.js) whose default map holds a well-filled life of travel from
// data/heavyTraveller.js: 36 trips (three to Vietnam, four to France, two to Japan), about 50
// places, several hundred photos in every country she went to, passport stamps, One Shots,
// moments, a bucket list, saved slideshows, a guess game, postcards, pins, flights, strings,
// capitals and goals. So every album view and slideshow has something to show.
//
// The rows and photo files are made by seed/travelHistory.js (taken out of here on 20 Dec
// 2026, when the showcase account, seed/showcase.js, came to be made the same way); this sets
// up her map and traveller and hands it her history.
import { prisma } from '../../src/prisma.js';
import {
  HEAVY_BUCKET_LIST,
  HEAVY_CAPITALS,
  HEAVY_GOALS,
  HEAVY_GUESS_GAME,
  HEAVY_LOOSE_PHOTOS,
  HEAVY_MOMENTS,
  HEAVY_ONE_SHOTS,
  HEAVY_PINS,
  HEAVY_POSTCARDS,
  HEAVY_SHOWS,
  HEAVY_STATES,
  HEAVY_TICKS,
  HEAVY_TRAVELLER,
  HEAVY_TRIPS,
  HEAVY_VISITS,
} from './data/heavyTraveller.js';
import { day } from './travel.js';
import { historyLandmarkSlugs, MEDIA_PICTURE_DIRS, plannedHistoryPhotos, seedTravelHistory } from './travelHistory.js';

export { webpSize } from './travelHistory.js';
export const HEAVY_PICTURE_DIRS = MEDIA_PICTURE_DIRS;

/** Maya's history, as seed/travelHistory.js takes one. */
export const HEAVY_HISTORY = {
  trips: HEAVY_TRIPS,
  loosePhotos: HEAVY_LOOSE_PHOTOS,
  visits: HEAVY_VISITS,
  ticks: HEAVY_TICKS,
  capitals: HEAVY_CAPITALS,
  oneShots: HEAVY_ONE_SHOTS,
  moments: HEAVY_MOMENTS,
  bucketList: HEAVY_BUCKET_LIST,
  shows: HEAVY_SHOWS,
  guessGame: HEAVY_GUESS_GAME,
  postcards: HEAVY_POSTCARDS,
  pins: HEAVY_PINS,
  states: HEAVY_STATES,
  goals: HEAVY_GOALS,
};

/**
 * Every photo the history makes, in the order taken: `{ slug, look, trip, stop, landmark,
 * countryCode, placeName, takenAt, gps, unconfirmed, hidden, caption, uploadAt }`. `landmark`
 * is set for photos with a position (taken at it), `look` the picture of one with none.
 */
export const plannedPhotos = ({ trips = HEAVY_TRIPS, loose = HEAVY_LOOSE_PHOTOS } = {}) => plannedHistoryPhotos({ trips, loose });

/** The slugs of every landmark the history names, its photos' too. -> a Set */
export const heavyLandmarkSlugs = (photos = plannedPhotos()) => historyLandmarkSlugs(HEAVY_HISTORY, photos);

/**
 * The heavy traveller's map: `email` owns it (its default map). `pictureDirs` is where the
 * pictures are (assets/media/ by default). -> counts of what was made, `photos: 0` when the
 * photos were skipped.
 */
export async function seedHeavyTraveller({ email = HEAVY_TRAVELLER.email, pictureDirs = HEAVY_PICTURE_DIRS } = {}) {
  const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
  const map = await prisma.travelMap.findFirstOrThrow({
    where: { ownerId: user.id, isDefault: true },
    select: { id: true, travellers: { select: { id: true }, orderBy: { position: 'asc' } } },
  });
  const me = map.travellers[0].id;

  // The map and its traveller
  const { name, lastName, birthDate, birthCountryCode, nationalityCode, homeCountryCode, favouriteCountryCode } = HEAVY_TRAVELLER.traveller;
  await prisma.travelMap.update({
    where: { id: map.id },
    data: { name: HEAVY_TRAVELLER.mapName, groupType: 'SOLO', splitUk: false, homeCountryCode: 'GB', linkAccess: 'ANYONE_WITH_LINK' },
  });
  await prisma.traveller.update({
    where: { id: me },
    data: { name, lastName, birthDate: day(birthDate), birthCountryCode, nationalityCode, homeCountryCode, favouriteCountryCode },
  });

  const { trips, places, photos, flights, oneShots, moments, bucketItems, shows, games, covers } = await seedTravelHistory({
    history: HEAVY_HISTORY,
    mapId: map.id,
    userId: user.id,
    travellerIds: { me },
    pictureDirs,
    label: 'The heavy traveller',
  });
  const counts = { trips, places, photos, flights, oneShots, moments, bucketItems, shows, games, covers };
  console.log(
    `✅ Seeded the heavy traveller on ${email}'s map: ${counts.trips} trips, ${counts.places} places, ${counts.photos} photos, ${counts.flights} flights, ${counts.oneShots} One Shots, ${counts.moments} moments, ${counts.shows} slideshows`,
  );
  return counts;
}
