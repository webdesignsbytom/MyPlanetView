// The Economy traveller's history (prisma/seed/data/economyTraveller.js) and the photos the seed
// makes from it (prisma/seed/economyTraveller.js): a free map filled to the plan's limits, 15
// countries of exactly 30 photos each, everything it names real, and nothing an Economy map
// couldn't hold.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it, vi } from 'vitest';

vi.mock('../src/prisma.js', () => ({ prisma: {} }));

const { plannedEconomyPhotos } = await import('../prisma/seed/economyTraveller.js');
const { MEDIA_PICTURE_DIRS } = await import('../prisma/seed/travelHistory.js');
const data = await import('../prisma/seed/data/economyTraveller.js');
const { seedAccounts } = await import('../prisma/seed/users.js');
const { LANDMARKS } = await import('../prisma/seed/data/landmarks.js');
const { UNESCO_LANDMARKS } = await import('../prisma/seed/data/landmarksUnesco.js');
const { COUNTRIES } = await import('../prisma/seed/data/countries.js');
const { slugify } = await import('../src/utils/slug.js');
const { countryAtPosition } = await import('../src/utils/countryLookup.js');
const { PLANS } = await import('../src/utils/constants/plans.js');
const { isOneShotKey, ONE_SHOT_BY_KEY } = await import('../src/utils/constants/oneShots.js');
const { isMomentKind } = await import('../src/utils/constants/momentKinds.js');
const { REGION_KEYS } = await import('../src/utils/constants/regions.js');
const { POSTCARD_LIMITS, POSTCARD_STYLES, canSendPostcardKind } = await import('../src/utils/postcards.js');
const { SHOW_SECONDS } = await import('../src/utils/photoShows.js');
const { CHALLENGE_LIMITS, CHALLENGE_MEASURES } = await import('../src/utils/challenges.js');

const read = (file) => JSON.parse(fs.readFileSync(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../src/data', file), 'utf8'));
const airports = read('airports.json');
const capitals = read('capitals.json');
const subdivisions = read('subdivisions.json');

const landmarks = new Map([...LANDMARKS, ...UNESCO_LANDMARKS].map((l) => [slugify(l.name), l]));
const countryCodes = new Set(COUNTRIES.map((c) => c.code));
const tripKeys = new Set(data.ECONOMY_TRIPS.map((t) => t.key));
const at = (iso) => new Date(`${iso}T00:00:00.000Z`).getTime();
const economy = PLANS.FREE.limits;

describe('the Economy traveller’s account', () => {
  it('is a seeded login on Economy, after Sam, so Sam is still the first Economy account', () => {
    const account = seedAccounts.find((a) => a.email === data.ECONOMY_TRAVELLER.email);
    expect(account).toMatchObject({ role: 'USER', plan: 'FREE', password: '12345678', name: 'Ella Brooks' });
    expect(seedAccounts.find((a) => a.plan === 'FREE').email).toBe('user@gmail.com');
  });
});

describe('the Economy traveller’s history', () => {
  it('names only real landmarks, places, airports, capitals and states', () => {
    const named = [
      ...data.ECONOMY_TRIPS.flatMap((t) => t.stops.flatMap((s) => [s.landmark, s.look, ...(s.sights ?? [])])),
      ...data.ECONOMY_LOOSE_PHOTOS.flatMap((l) => [l.landmark, l.look]),
      ...data.ECONOMY_TICKS.map((t) => t.landmark),
      ...data.ECONOMY_MOMENTS.flatMap((m) => [m.landmark, m.photos?.landmark, m.photos?.look]),
      ...data.ECONOMY_BUCKET_LIST.flatMap((b) => [b.landmark, b.tick?.photos?.landmark, b.tick?.photos?.look]),
      ...data.ECONOMY_ONE_SHOTS.flatMap((s) => [s.photos?.landmark]),
      ...data.ECONOMY_GUESS_GAME.landmarks,
    ].filter(Boolean);
    expect(named.filter((slug) => !landmarks.has(slug))).toEqual([]);

    const places = [
      ...data.ECONOMY_COUNTRIES,
      ...data.ECONOMY_TRIPS.flatMap((t) => t.stops.map((s) => s.countryCode)),
      ...data.ECONOMY_LOOSE_PHOTOS.map((l) => l.countryCode).filter(Boolean),
      ...data.ECONOMY_VISITS.map((v) => v.countryCode),
      ...data.ECONOMY_MOMENTS.map((m) => m.countryCode),
      ...data.ECONOMY_ONE_SHOTS.map((s) => s.countryCode),
      ...data.ECONOMY_PINS.map((p) => p.countryCode),
      ...data.ECONOMY_POSTCARDS.map((p) => p.countryCode),
    ];
    expect(places.filter((code) => !countryCodes.has(code))).toEqual([]);

    const flights = data.ECONOMY_TRIPS.flatMap((t) => t.flights ?? []);
    expect(flights.flatMap(([from, to]) => [from, to]).filter((code) => !airports[code])).toEqual([]);
    expect(data.ECONOMY_CAPITALS.filter((name) => !capitals.some((c) => c.name === name))).toEqual([]);
    expect(Object.values(data.ECONOMY_STATES).flat().filter((code) => !subdivisions[code])).toEqual([]);
  });

  it('keeps to the site’s own lists: One Shots, moment kinds, regions, styles, seconds', () => {
    expect(data.ECONOMY_ONE_SHOTS.filter((s) => !isOneShotKey(s.itemKey)).map((s) => s.itemKey)).toEqual([]);
    expect(new Set(data.ECONOMY_ONE_SHOTS.map((s) => s.itemKey)).size).toBe(data.ECONOMY_ONE_SHOTS.length);
    // A One Shot's photo stands in for the item's picture: never one on an animal
    const withPhotos = data.ECONOMY_ONE_SHOTS.filter((s) => s.photos);
    expect(withPhotos.filter((s) => ONE_SHOT_BY_KEY.get(s.itemKey)?.list === 'WILDLIFE').map((s) => s.itemKey)).toEqual([]);
    expect(data.ECONOMY_MOMENTS.filter((m) => !isMomentKind(m.kind))).toEqual([]);
    expect(data.ECONOMY_GOALS.filter((g) => g.region && !REGION_KEYS.includes(g.region))).toEqual([]);
    expect(data.ECONOMY_SHOWS.every((s) => SHOW_SECONDS.includes(s.seconds))).toBe(true);
    const onTrips = [...data.ECONOMY_MOMENTS, ...data.ECONOMY_ONE_SHOTS, ...data.ECONOMY_BUCKET_LIST.map((b) => b.tick).filter(Boolean)].map((x) => x.trip).filter(Boolean);
    expect(onTrips.filter((key) => !tripKeys.has(key))).toEqual([]);
  });

  it('holds only what an Economy map can: two slideshows and country postcards', () => {
    expect(data.ECONOMY_SHOWS).toHaveLength(economy.photoShows);
    expect(data.ECONOMY_POSTCARDS.every((p) => canSendPostcardKind('FREE', p.kind))).toBe(true);
    expect(data.ECONOMY_POSTCARDS.every((p) => POSTCARD_STYLES.includes(p.style) && p.message.length <= POSTCARD_LIMITS.message)).toBe(true);
  });

  it('is well filled: several trips, planned ones, a bucket list half ticked, goals and pins', () => {
    expect(data.ECONOMY_TRIPS.filter((t) => t.status === 'COMPLETED').length).toBeGreaterThanOrEqual(15);
    expect(data.ECONOMY_TRIPS.some((t) => t.status === 'PLANNED' && !t.startDate)).toBe(true);
    expect(data.ECONOMY_TRIPS.some((t) => t.status === 'PLANNED' && t.startDate)).toBe(true);
    expect(data.ECONOMY_ONE_SHOTS.length).toBeGreaterThanOrEqual(15);
    expect(data.ECONOMY_BUCKET_LIST.filter((b) => b.tick).length).toBeGreaterThanOrEqual(5);
    expect(data.ECONOMY_BUCKET_LIST.filter((b) => !b.tick).length).toBeGreaterThanOrEqual(5);
    expect(data.ECONOMY_MOMENTS.length).toBeGreaterThanOrEqual(20);
    expect(data.ECONOMY_GOALS.length).toBeGreaterThanOrEqual(4);
    // The countries she's been to are the 15, no more: the wishes and planned trips aren't
    const been = new Set([...data.ECONOMY_TRIPS.filter((t) => t.status === 'COMPLETED').flatMap((t) => t.stops.map((s) => s.countryCode)), ...data.ECONOMY_LOOSE_PHOTOS.map((l) => l.countryCode).filter(Boolean), ...data.ECONOMY_VISITS.filter((v) => v.status !== 'WANT_TO_GO').map((v) => v.countryCode)]);
    expect([...been].sort()).toEqual([...data.ECONOMY_COUNTRIES].sort());
    expect(data.ECONOMY_COUNTRIES).toHaveLength(15);
  });

  it('flies within each trip’s days, and each stop keeps within them', () => {
    for (const trip of data.ECONOMY_TRIPS.filter((t) => t.startDate && t.endDate)) {
      for (const [, , on] of trip.flights ?? []) {
        expect(at(on)).toBeGreaterThanOrEqual(at(trip.startDate));
        expect(at(on)).toBeLessThanOrEqual(at(trip.endDate));
      }
      for (const stop of trip.stops) {
        expect(at(stop.arriveOn)).toBeGreaterThanOrEqual(at(trip.startDate));
        expect(at(stop.leaveOn)).toBeLessThanOrEqual(at(trip.endDate));
      }
    }
  });

  it('has friends challenges of several kinds, one finished, each within the limits', () => {
    const challenges = data.ECONOMY_CHALLENGES;
    expect(challenges.every((c) => CHALLENGE_MEASURES.includes(c.measure) && c.title.length <= CHALLENGE_LIMITS.title)).toBe(true);
    expect(new Set(challenges.map((c) => c.measure)).size).toBe(challenges.length);
    expect(challenges.some((c) => c.settle && c.endsOn < '2026-12-01')).toBe(true);
    for (const c of challenges) {
      expect([c.startedBy, ...c.members]).toContain(data.ECONOMY_TRAVELLER.email);
      expect(c.members.length + 1).toBeLessThanOrEqual(CHALLENGE_LIMITS.members);
      expect((c.items ?? []).length).toBeLessThanOrEqual(CHALLENGE_LIMITS.items);
      expect((c.items ?? []).every((i) => i.title.length <= CHALLENGE_LIMITS.itemTitle)).toBe(true);
      if (c.measure === 'OWN_RESULTS') expect(c.resultName.length).toBeLessThanOrEqual(CHALLENGE_LIMITS.resultName);
    }
    // The other accounts are the dev seed's
    const seeded = new Set(seedAccounts.map((a) => a.email));
    const named = [...challenges.flatMap((c) => [c.startedBy, ...c.members]), data.ECONOMY_VS_GROUP.startedBy, ...data.ECONOMY_VS_GROUP.members];
    expect(named.filter((email) => !seeded.has(email))).toEqual([]);
  });
});

describe('the Economy traveller’s photos', () => {
  const photos = plannedEconomyPhotos();
  const inCountry = (code) => photos.filter((p) => p.countryCode === code).length;

  it('fill each of her 15 countries to Economy’s cap, exactly, and nowhere else', () => {
    expect(data.ECONOMY_PHOTOS_PER_COUNTRY).toBe(economy.photosPerCountry);
    for (const code of data.ECONOMY_COUNTRIES) expect([code, inCountry(code)]).toEqual([code, economy.photosPerCountry]);
    expect(photos.filter((p) => p.countryCode && !data.ECONOMY_COUNTRIES.includes(p.countryCode))).toEqual([]);
    // The photos with no country count as a gallery of their own, under the same cap
    const unplaced = photos.filter((p) => !p.countryCode).length;
    expect(unplaced).toBeGreaterThan(0);
    expect(unplaced).toBeLessThanOrEqual(economy.photosPerCountry);
  });

  // An upload's country comes from its position: each landmark she photographed is in its stop's
  // country (or at sea, where the stop's country is kept), so no country goes over or under
  it('are taken at landmarks whose position is in the photo’s own country', () => {
    const wrong = [...new Map(photos.filter((p) => p.landmark).map((p) => [p.landmark, p.countryCode]))]
      .map(([slug, code]) => [slug, code, countryAtPosition(landmarks.get(slug).latitude, landmarks.get(slug).longitude)])
      .filter(([, code, found]) => found !== null && found !== code);
    expect(wrong).toEqual([]);
  });

  it('are the same every seed, within their stops’ days, uploaded after they were taken', () => {
    expect(plannedEconomyPhotos().map((p) => [p.slug, p.takenAt.toISOString()])).toEqual(photos.map((p) => [p.slug, p.takenAt.toISOString()]));
    for (const photo of photos.filter((p) => p.trip)) {
      const stop = data.ECONOMY_TRIPS.find((t) => t.key === photo.trip).stops[photo.stopIndex];
      expect(photo.countryCode).toBe(stop.countryCode);
      expect(photo.takenAt.getTime()).toBeGreaterThanOrEqual(at(stop.arriveOn));
      expect(photo.takenAt.getTime()).toBeLessThan(at(stop.leaveOn) + 24 * 60 * 60 * 1000);
      expect(photo.uploadAt.getTime()).toBeGreaterThan(photo.takenAt.getTime());
    }
    expect(photos.every((p) => p.takenAt < new Date('2026-12-29T00:00:00Z'))).toBe(true);
  });

  it('include photos on no trip, hidden ones and ones left to confirm', () => {
    expect(photos.filter((p) => !p.trip).length).toBeGreaterThan(40);
    expect(photos.filter((p) => p.hidden)).toHaveLength(data.ECONOMY_TRIPS.filter((t) => t.hidden).length);
    expect(photos.some((p) => p.unconfirmed)).toBe(true);
    expect(photos.every((p) => (p.landmark ? !p.look : p.look))).toBe(true);
  });

  it('give every proof and guess-game round a photo of its landmark', () => {
    const shot = new Set(photos.filter((p) => p.landmark && !p.hidden).map((p) => p.landmark));
    const proofs = data.ECONOMY_CHALLENGES.flatMap((c) => [...(c.items ?? []).map((i) => i.proof).filter(Boolean), ...(c.proofs ?? [])]);
    expect(proofs.filter((p) => !shot.has(p.landmark)).map((p) => p.landmark)).toEqual([]);
    expect(data.ECONOMY_GUESS_GAME.landmarks.filter((slug) => !shot.has(slug))).toEqual([]);
  });

  it('each has a picture in assets/media', () => {
    const postcards = new Set(fs.readdirSync(MEDIA_PICTURE_DIRS.postcard));
    const listed = fs.readdirSync(MEDIA_PICTURE_DIRS.landmark);
    const slugs = [...new Set(photos.map((p) => p.slug))];
    expect(slugs.filter((slug) => !postcards.has(`${slug}-1200.webp`) && !listed.some((f) => f.startsWith(`${slug}-`) && f.endsWith('.webp')))).toEqual([]);
  });
});
