// The day a landmark ticked "been here" was visited (2 Jan 2027, the user: "start adding dates to
// these landmarks ... so it can count them", the year in travel): from what the map knows, in
// order, and only from a strong match.
import { describe, expect, it } from 'vitest';
import { landmarkBox, landmarkVisitDay, stopAtLandmark } from '../src/utils/landmarkVisitDay.js';
import { distanceMeters } from '../src/utils/distance.js';

const NOW = new Date('2027-01-02T12:00:00Z');
const COLOSSEUM = { id: 'lm-colosseum', latitude: 41.8902, longitude: 12.4922, matchRadiusM: 500 };
// About 200 m and about 3.5 km away
const NEAR = { latitude: 41.8915, longitude: 12.494 };
const FAR = { latitude: 41.9029, longitude: 12.4534 };
const stop = (extra = {}) => ({ landmarkId: null, latitude: null, longitude: null, arriveOn: null, trip: { startDate: null }, ...extra });

describe('stopAtLandmark', () => {
  it('is a stop that is the landmark, or whose exact spot is within its match radius', () => {
    expect(distanceMeters(NEAR.latitude, NEAR.longitude, COLOSSEUM.latitude, COLOSSEUM.longitude)).toBeLessThan(500);
    expect(stopAtLandmark(stop({ landmarkId: 'lm-colosseum' }), COLOSSEUM)).toBe(true);
    expect(stopAtLandmark(stop(NEAR), COLOSSEUM)).toBe(true);
    expect(stopAtLandmark(stop(FAR), COLOSSEUM)).toBe(false);
    // Another landmark, or only the country or town: too weak a match
    expect(stopAtLandmark(stop({ landmarkId: 'lm-trevi' }), COLOSSEUM)).toBe(false);
    expect(stopAtLandmark(stop(), COLOSSEUM)).toBe(false);
    expect(stopAtLandmark(null, COLOSSEUM)).toBe(false);
  });

  it('keeps to the radius the landmark has', () => {
    expect(stopAtLandmark(stop(NEAR), { ...COLOSSEUM, matchRadiusM: 100 })).toBe(false);
    expect(stopAtLandmark(stop(FAR), { ...COLOSSEUM, matchRadiusM: 5000 })).toBe(true);
  });
});

describe('landmarkBox', () => {
  it('holds every spot within the radius, and not much more', () => {
    const box = landmarkBox(COLOSSEUM);
    expect(NEAR.latitude).toBeGreaterThan(box.minLat);
    expect(NEAR.latitude).toBeLessThan(box.maxLat);
    expect(NEAR.longitude).toBeGreaterThan(box.minLng);
    expect(NEAR.longitude).toBeLessThan(box.maxLng);
    expect(FAR.longitude).toBeLessThan(box.minLng);
    // The corners of the radius north and east are inside
    const north = COLOSSEUM.latitude + 500 / 111195;
    expect(north).toBeLessThan(box.maxLat);
    expect(distanceMeters(COLOSSEUM.latitude, box.maxLng, COLOSSEUM.latitude, COLOSSEUM.longitude)).toBeGreaterThan(500);
  });
});

describe('landmarkVisitDay', () => {
  it('takes the earliest day a photo matched to it was taken first', () => {
    const day = landmarkVisitDay(
      {
        landmark: COLOSSEUM,
        photoTakenAts: [new Date('2019-07-15T18:00:00Z'), new Date('2019-07-14T09:00:00Z')],
        stops: [stop({ landmarkId: 'lm-colosseum', arriveOn: new Date('2010-01-01') })],
        visit: { status: 'VISITED', firstVisitedOn: new Date('2005-05-05') },
      },
      NOW,
    );
    expect(day).toBe('2019-07-14');
  });

  it('else the earliest completed trip’s stop at it: its arrival, else its trip’s start', () => {
    const stops = [
      stop({ landmarkId: 'lm-colosseum', arriveOn: new Date('2018-03-02') }),
      stop({ ...NEAR, trip: { startDate: new Date('2016-09-01') } }),
      // Far off, and in the town only: never
      stop({ ...FAR, arriveOn: new Date('2001-01-01') }),
    ];
    expect(landmarkVisitDay({ landmark: COLOSSEUM, stops, visit: { status: 'VISITED', firstVisitedOn: new Date('2000-01-01') } }, NOW)).toBe('2016-09-01');
  });

  it('else the "First went" of its place, when it’s visited, never lived in', () => {
    expect(landmarkVisitDay({ landmark: COLOSSEUM, visit: { status: 'VISITED', firstVisitedOn: new Date('2012-02-04') } }, NOW)).toBe('2012-02-04');
    expect(landmarkVisitDay({ landmark: COLOSSEUM, visit: { status: 'LIVED', firstVisitedOn: new Date('1990-01-01') } }, NOW)).toBeNull();
    expect(landmarkVisitDay({ landmark: COLOSSEUM, visit: { status: 'WANT_TO_GO', firstVisitedOn: new Date('2012-02-04') } }, NOW)).toBeNull();
    expect(landmarkVisitDay({ landmark: COLOSSEUM, visit: { status: 'VISITED', firstVisitedOn: null } }, NOW)).toBeNull();
  });

  it('else none', () => {
    expect(landmarkVisitDay({ landmark: COLOSSEUM }, NOW)).toBeNull();
    expect(landmarkVisitDay({ landmark: COLOSSEUM, photoTakenAts: [null], stops: [stop({ landmarkId: 'lm-colosseum' })] }, NOW)).toBeNull();
  });

  it('passes over a day no visit could have (before 1900, after tomorrow) for the next one', () => {
    const day = landmarkVisitDay(
      {
        landmark: COLOSSEUM,
        photoTakenAts: [new Date('1899-12-31'), new Date('2030-01-01')],
        stops: [stop({ landmarkId: 'lm-colosseum', arriveOn: new Date('2028-01-01') })],
        visit: { status: 'VISITED', firstVisitedOn: new Date('2014-08-01') },
      },
      NOW,
    );
    expect(day).toBe('2014-08-01');
  });
});
