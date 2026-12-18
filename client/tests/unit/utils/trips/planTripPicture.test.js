import { describe, expect, it } from 'vitest';
import { PLAN_TRIP_WORLD, planTripLandmark, planTripPicture } from '@/utils/trips/planTripPicture';

// Made-up data in the shape of the real lists (landmarks.generated.js, postcardPhotos.js,
// landmarkPhotos.js)
const landmark = (slug, name, wikidataId) => ({ slug, name, wikidataId });
const RUINS = landmark('ruins', 'Ruins', 'Q1');
const OLD_TOWN = landmark('old-town', 'Old Town', 'Q2');
const PARK = landmark('park', 'Park', 'Q3');
const LAKE = landmark('lake', 'Lake', 'Q4');
const PHOTOS = {
  LICENCES: [
    ['CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0'],
    ['CC0', ''],
  ],
  LANDMARK_PHOTOS: {
    ruins: [480, 320, 'Ana', 0, 'Ruins one.jpg'],
    'old-town': [480, 320, 'Ben', 1, 'Old town.jpg'],
    park: [480, 320, 'Cai', 0, 'Park.jpg'],
    lake: [480, 360, 'Dee', 0, 'Lake view.jpg'],
  },
};

describe('the trip planner’s picture', () => {
  it('picks the landmark the country’s guide lists first among those with a postcard photo', () => {
    const data = { famous: [OLD_TOWN, RUINS], postcardPhotos: { ruins: 'l', 'old-town': 'c' }, photos: PHOTOS };
    expect(planTripLandmark([RUINS, OLD_TOWN, PARK], data)).toBe(OLD_TOWN);
  });

  it('then landmarks before cities before the wilderness, then A to Z', () => {
    const data = { famous: [], postcardPhotos: { park: 'w', 'old-town': 'c', ruins: 'l' }, photos: PHOTOS };
    expect(planTripLandmark([PARK, OLD_TOWN, RUINS], data)).toBe(RUINS);
    expect(planTripLandmark([PARK, OLD_TOWN], data)).toBe(OLD_TOWN);
    const twoParks = { famous: [], postcardPhotos: { park: 'w', lake: 'w' }, photos: PHOTOS };
    expect(planTripLandmark([PARK, LAKE], twoParks)).toBe(LAKE);
  });

  it('prefers a postcard’s big photo to a better-known landmark’s small one', () => {
    const data = { famous: [RUINS, PARK], postcardPhotos: { park: 'w' }, photos: PHOTOS };
    expect(planTripLandmark([RUINS, PARK], data)).toBe(PARK);
  });

  it('falls back to a landmark list’s small photo, then to nothing', () => {
    expect(planTripLandmark([PARK, RUINS], { famous: [RUINS], postcardPhotos: {}, photos: PHOTOS })).toBe(RUINS);
    expect(planTripLandmark([landmark('nowhere', 'Nowhere', 'Q9')], { postcardPhotos: {}, photos: PHOTOS })).toBeNull();
    expect(planTripLandmark([], { postcardPhotos: {}, photos: PHOTOS })).toBeNull();
  });

  it('gives a postcard photo’s 1200 px copy with the Commons photo’s credit', () => {
    const picture = planTripPicture([RUINS], { postcardPhotos: { ruins: 'l' }, photos: PHOTOS });
    expect(picture.key).toBe('ruins');
    expect(picture.src).toMatch(/postcardPhotos\/ruins-1200\.webp$/);
    expect(picture.alt).toBe('Ruins');
    expect(picture.credit).toEqual({
      author: 'Ana',
      licence: 'CC BY 4.0',
      licenceUrl: 'https://creativecommons.org/licenses/by/4.0',
      source: 'https://commons.wikimedia.org/wiki/File:Ruins_one.jpg',
    });
  });

  it('gives a landmark list’s photo as AVIF and WebP when there’s no postcard copy', () => {
    const picture = planTripPicture([LAKE], { postcardPhotos: {}, photos: PHOTOS });
    expect(picture.src).toMatch(/landmarkPhotos\/lake-480\.webp$/);
    expect(picture.avif).toMatch(/landmarkPhotos\/lake-480\.avif$/);
    expect(picture.credit.author).toBe('Dee');
  });

  // 19 Dec 2026, the user's wish: with no place, "a picture of the world … but lots of countries"
  it('never shows a postcard photo without its credit, and shows the world for a place with none', () => {
    expect(planTripPicture([RUINS], { postcardPhotos: { ruins: 'l' }, photos: null })).toBe(PLAN_TRIP_WORLD);
    expect(planTripPicture([], { postcardPhotos: {}, photos: PHOTOS })).toBe(PLAN_TRIP_WORLD);
    // Drawn from the map's own outlines, so no photo and no credit line
    expect(PLAN_TRIP_WORLD).toEqual({ key: 'world', world: true, credit: null });
  });
});
