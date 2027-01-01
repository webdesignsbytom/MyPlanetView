// The showcase account's data (prisma/seed/data/showcase.js) and the photos the seed makes
// from it (prisma/seed/showcase.js, through seed/travelHistory.js): everything it names is
// real, every photo falls in its stop's days, the photos that show on screen never repeat,
// every pick finds a photo, and the strings never tangle.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it, vi } from 'vitest';

vi.mock('../src/prisma.js', () => ({ prisma: {} }));
vi.mock('../src/auth.js', () => ({ deleteUserMedia: vi.fn(), disableAuthEmails: vi.fn() }));

const { demoMapKeeps, onDemoMap, pickPhoto, SHOWCASE_EMAILS, SHOWCASE_HISTORIES, showcaseLandmarkSlugs, showcasePeoplePictures, signatureFor } = await import('../prisma/seed/showcase.js');
const { isPeoplePicture, keptHistoryPhotos, MEDIA_PICTURE_DIRS, plannedHistoryPhotos, readShot } = await import('../prisma/seed/travelHistory.js');
const data = await import('../prisma/seed/data/showcase.js');
const { BusinessUrl } = await import('../src/utils/constants/siteConstants.js');
const { LICENCES, LANDMARK_PHOTOS } = await import('../../client/src/utils/map/landmarkPhotos.js');
const { LANDMARKS } = await import('../prisma/seed/data/landmarks.js');
const { UNESCO_LANDMARKS } = await import('../prisma/seed/data/landmarksUnesco.js');
const { COUNTRIES } = await import('../prisma/seed/data/countries.js');
const { slugify } = await import('../src/utils/slug.js');
const { isOneShotKey } = await import('../src/utils/constants/oneShots.js');
const { parseVisitedLook } = await import('../src/utils/mapDesigns.js');
const { isMomentKind } = await import('../src/utils/constants/momentKinds.js');
const { REGION_KEYS } = await import('../src/utils/constants/regions.js');
const { POSTCARD_FRONT_FONTS, POSTCARD_MESSAGE_FONTS, POSTCARD_STYLES, parsePostcardInput } = await import('../src/utils/postcards.js');
const { parsePeopleMet } = await import('../src/utils/moments.js');
const { SHOW_SECONDS } = await import('../src/utils/photoShows.js');
const { normaliseShareCode } = await import('../src/utils/shareCodes.js');
const { parseSignature } = await import('../src/utils/travellerPassport.js');
const { cleanMapSettings } = await import('../src/utils/mapSettings.js');
const { CHALLENGE_MEASURES, challengeStatus, parseChallengeInput } = await import('../src/utils/challenges.js');
const { SHOP_PRODUCTS } = await import('../src/utils/constants/shopProducts.js');
const { parseRecipient } = await import('../src/utils/shop.js');

// Hannah's address before the site's domain
const HANNAH_OLD = 'hannahtaylor@gmail.com';

const read = (file) => JSON.parse(fs.readFileSync(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../src/data', file), 'utf8'));
const airports = read('airports.json');
const capitals = read('capitals.json');
const subdivisions = read('subdivisions.json');

const landmarkSlugs = new Set([...LANDMARKS, ...UNESCO_LANDMARKS].map((l) => slugify(l.name)));
const countryCodes = new Set(COUNTRIES.map((c) => c.code));
const regionCodes = new Set(COUNTRIES.filter((c) => c.kind === 'REGION').map((c) => c.code));
const DAY = 24 * 60 * 60 * 1000;
const at = (iso) => new Date(`${iso}T00:00:00.000Z`).getTime();
const histories = Object.entries(SHOWCASE_HISTORIES);
const hannah = data.HANNAH_HISTORY;
const photosOf = (history) => plannedHistoryPhotos({ trips: history.trips, loose: history.loosePhotos });

// Each pick of photos a history makes (a moment's, a One Shot's, a ticked bucket item's, a
// pin visit's), as `{ landmark, look, picture, trip }`
function picksOf(history) {
  const list = (photos, trip) => [photos].flat().filter(Boolean).map((p) => ({ trip, ...p }));
  return [
    ...(history.moments ?? []).flatMap((m) => list(m.photos)),
    ...(history.oneShots ?? []).flatMap((o) => list(o.photos, o.trip)),
    ...(history.bucketList ?? []).flatMap((b) => list(b.tick?.photos)),
    ...(history.pins ?? []).flatMap((p) => p.visits.flatMap((v) => (v.photos?.pictures ?? []).map((picture) => ({ picture, trip: v.photos.trip })))),
  ];
}

describe('the showcase’s data', () => {
  it('names only real landmarks, places, airports, capitals and states', () => {
    expect([...showcaseLandmarkSlugs()].filter((slug) => !landmarkSlugs.has(slug))).toEqual([]);
    for (const [, history] of histories) {
      const pictures = photosOf(history).map((p) => p.slug).filter((slug) => !isPeoplePicture(slug));
      expect(pictures.filter((slug) => !landmarkSlugs.has(slug))).toEqual([]);
      const places = [
        ...history.trips.flatMap((t) => t.stops.map((s) => s.countryCode)),
        ...(history.loosePhotos ?? []).map((l) => l.countryCode).filter(Boolean),
        ...(history.visits ?? []).map((v) => v.countryCode),
        ...(history.moments ?? []).map((m) => m.countryCode),
        ...(history.oneShots ?? []).map((o) => o.countryCode),
        ...(history.pins ?? []).map((p) => p.countryCode),
      ];
      expect(places.filter((code) => !countryCodes.has(code))).toEqual([]);
      const flights = history.trips.flatMap((t) => t.flights ?? []);
      expect(flights.flatMap(([from, to]) => [from, to]).filter((code) => !airports[code])).toEqual([]);
      expect((history.capitals ?? []).filter((name) => !capitals.some((c) => c.name === name))).toEqual([]);
      expect(Object.values(history.states ?? {}).flat().filter((code) => !subdivisions[code])).toEqual([]);
    }
  });

  it('keeps to the site’s own lists: One Shots, moment kinds, regions, styles, seconds, settings', () => {
    for (const [, history] of histories) {
      const shots = history.oneShots ?? [];
      expect(shots.filter((s) => !isOneShotKey(s.itemKey)).map((s) => s.itemKey)).toEqual([]);
      expect(new Set(shots.map((s) => s.itemKey)).size).toBe(shots.length);
      expect((history.moments ?? []).filter((m) => !isMomentKind(m.kind))).toEqual([]);
      expect((history.goals ?? []).filter((g) => g.region && !REGION_KEYS.includes(g.region))).toEqual([]);
      // Everything on a trip names one that's there
      const tripKeys = new Set(history.trips.map((t) => t.key));
      const onTrips = [...(history.moments ?? []), ...shots, ...(history.bucketList ?? []).map((b) => b.tick).filter(Boolean)].map((x) => x.trip).filter(Boolean);
      expect(onTrips.filter((key) => !tripKeys.has(key))).toEqual([]);
    }
    expect(hannah.postcards.every((p) => POSTCARD_STYLES.includes(p.style) && p.message.length <= 400)).toBe(true);
    // Each card as the site would take it (a landmark's id stands in for its slug), and between
    // them every lettering on the front and every hand on the back
    for (const card of hannah.postcards) {
      const checked = parsePostcardInput({ ...card, landmarkId: card.landmark ? '00000000-0000-4000-8000-000000000000' : undefined });
      expect(checked.ok, `${card.countryCode}: ${checked.error}`).toBe(true);
      expect(checked.value.frontLines).toEqual(card.frontLines ?? []);
    }
    expect(new Set(hannah.postcards.map((p) => p.frontFont))).toEqual(new Set(POSTCARD_FRONT_FONTS));
    expect(new Set(hannah.postcards.map((p) => p.messageFont))).toEqual(new Set(POSTCARD_MESSAGE_FONTS));
    expect(hannah.postcards.some((p) => p.frontLines?.length)).toBe(true);
    // The people who came along on a trip, as the trip page takes them
    const withCompanions = hannah.trips.filter((t) => t.companions);
    expect(withCompanions.length).toBeGreaterThan(0);
    for (const trip of withCompanions) expect(parsePeopleMet(trip.companions), trip.key).toEqual({ ok: true, value: trip.companions });
    expect(hannah.shows.every((s) => SHOW_SECONDS.includes(s.seconds))).toBe(true);
    expect(cleanMapSettings(data.HANNAH.mapSettings)).toEqual({ ok: true, value: data.HANNAH.mapSettings });
  });

  it('is Hannah: about thirty countries on every continent, the UK in its four nations, England home', () => {
    const been = new Set([
      ...hannah.trips.filter((t) => t.status !== 'PLANNED').flatMap((t) => t.stops.map((s) => s.countryCode)),
      ...hannah.loosePhotos.map((l) => l.countryCode).filter(Boolean),
      ...hannah.visits.filter((v) => v.status !== 'WANT_TO_GO').map((v) => v.countryCode),
    ]);
    const countries = [...been].filter((code) => !regionCodes.has(code) && code !== 'AQ');
    expect(countries.length).toBeGreaterThanOrEqual(28);
    expect(countries.length).toBeLessThanOrEqual(36);
    // The USA but neither of its neighbours, so North America isn't one block of the visited
    // colour on her map (23 Dec 2026, the user's wish): nothing of hers names Canada or Mexico
    expect(been.has('US')).toBe(true);
    expect(JSON.stringify(hannah)).not.toMatch(/"(CA|MX)"/);
    const continents = new Set([...been].map((code) => COUNTRIES.find((c) => c.code === code).continent).filter(Boolean));
    expect(continents.size).toBe(7);
    expect(['XE', 'XC', 'XW', 'XI'].every((code) => been.has(code))).toBe(true);
    expect(hannah.visits.find((v) => v.countryCode === 'XE')).toMatchObject({ status: 'LIVED' });
    expect(data.HANNAH.traveller).toMatchObject({ birthCountryCode: 'GB', homeCountryCode: 'GB' });
    expect(data.HANNAH.mapSettings.distanceUnit).toBe('miles');
    // Her places been to: badge and deep purple (the user's pick), a look the site takes
    expect(parseVisitedLook(data.HANNAH.visitedLook)).toEqual({ data: { visitedLook: 'BOTH', visitedColour: '#4c1d95' } });
    expect(new Set(hannah.trips.map((t) => t.status))).toEqual(new Set(['COMPLETED', 'ACTIVE', 'PLANNED']));
    expect(data.HANNAH.subscription).toMatchObject({ plan: 'PREMIUM', extraMaps: 0 });
  });

  it('flies within each trip’s days, and each stop keeps within them', () => {
    for (const [, history] of histories) {
      for (const trip of history.trips.filter((t) => t.startDate && t.endDate)) {
        for (const [, , on] of trip.flights ?? []) {
          // To the airport the day before (Antarctica's trip), home the day after
          expect(at(on)).toBeGreaterThanOrEqual(at(trip.startDate) - DAY);
          expect(at(on)).toBeLessThanOrEqual(at(trip.endDate) + DAY);
        }
        for (const stop of trip.stops) {
          expect(at(stop.arriveOn)).toBeGreaterThanOrEqual(at(trip.startDate));
          expect(at(stop.leaveOn)).toBeLessThanOrEqual(at(trip.endDate));
        }
      }
    }
  });

  it('ties strings that never tangle: three lines out from home, each other place on two at most', () => {
    const { visited, planned } = hannah.strings;
    const been = new Set([...photosOf(hannah).map((p) => p.countryCode), ...hannah.visits.map((v) => v.countryCode), ...hannah.trips.flatMap((t) => t.stops.map((s) => s.countryCode))]);
    for (const [a, b] of [...visited, ...planned]) {
      expect(a).not.toBe(b);
      expect(been.has(a) && been.has(b)).toBe(true);
    }
    const ends = visited.flat().reduce((count, code) => count.set(code, (count.get(code) ?? 0) + 1), new Map());
    expect(ends.get('XE')).toBe(3);
    expect([...ends].filter(([code, n]) => code !== 'XE' && n > 2)).toEqual([]);
    expect(new Set(visited.map((pair) => [...pair].sort().join())).size).toBe(visited.length);
  });

  it('has the couple’s and family’s people, and Ben’s and the children’s birthdays', () => {
    expect(data.COUPLE_MAP.travellers).toEqual(['hannah', 'ben']);
    expect(data.FAMILY_MAP.travellers).toEqual(['hannah', 'ben', 'joel', 'claire']);
    for (const map of [data.COUPLE_MAP, data.FAMILY_MAP]) {
      const who = [...map.history.trips, ...(map.history.moments ?? []), ...(map.history.oneShots ?? [])].flatMap((x) => x.who ?? []);
      expect(who.filter((key) => !map.travellers.includes(key))).toEqual([]);
    }
    expect(data.FAMILY_MAP.children.joel.birthDate < data.FAMILY_MAP.children.claire.birthDate).toBe(true);
    expect(data.BEN_TRAVELLER.lastName).toBe('Taylor');
  });

  it('gives every challenge and Vs group a join code the site reads, and everyone an address on the site’s own domain, her friends’ made of their names', () => {
    const codes = [...data.SHOWCASE_CHALLENGES.map((c) => c.code), ...data.SHOWCASE_VS_GROUPS.map((g) => g.code)].map(normaliseShareCode);
    expect(codes.every(Boolean)).toBe(true);
    expect(new Set(codes).size).toBe(codes.length);
    // On the site's own domain (26 Dec 2026): Hannah's main map is the demo map shared from the
    // live site, and no stranger has one of these addresses to get her invites
    expect(data.FRIENDS.map((p) => p.email)).toEqual(data.FRIENDS.map((p) => `${p.name.toLowerCase().replace(/[^a-z]/g, '')}@${BusinessUrl}`));
    expect(data.SHOWCASE_SHARING.invites.every((i) => i.email.endsWith(`@${BusinessUrl}`))).toBe(true);
    expect(data.HANNAH.email).toBe(`hannah@${BusinessUrl}`);
    // The earlier addresses, which the next run removes: the first runs' (ones no real person has)
    // and the Gmail ones before the domain, none of them in use now
    expect(data.OLD_SHOWCASE_EMAILS.filter((email) => !email.endsWith('@example.com'))).toEqual([HANNAH_OLD, ...data.FRIENDS.map((p) => p.email.replace(`@${BusinessUrl}`, '@gmail.com'))]);
    expect(data.OLD_SHOWCASE_EMAILS.some((email) => SHOWCASE_EMAILS.includes(email))).toBe(false);
    expect(new Set(SHOWCASE_EMAILS).size).toBe(SHOWCASE_EMAILS.length);
    expect(data.HANNAH_GUESS_GAME.plays.every((p) => p.points.length === data.HANNAH_GUESS_GAME.landmarks.length && p.points.every((n) => n >= 0 && n <= 1000))).toBe(true);
  });
});

describe('the showcase’s friends and what they share', () => {
  const keys = new Set(['hannah', ...data.FRIENDS.map((f) => f.key)]);
  // The map each person's challenges count, and their own
  const challengeHistory = (key) => (key === 'hannah' ? hannah : key === 'ben' ? data.COUPLE_MAP.history : data.FRIENDS.find((f) => f.key === key).history);
  const ownHistory = (key) => (key === 'hannah' ? hannah : data.FRIENDS.find((f) => f.key === key).history);
  const status = (spec) =>
    challengeStatus({ startsOn: spec.startsOn ? new Date(spec.startsOn) : null, endsOn: spec.endsOn ? new Date(spec.endsOn) : null }, new Date('2026-12-21T12:00:00Z'));

  it('has a challenge of every kind, each one the site takes, at every stage on 21 Dec 2026', () => {
    for (const spec of data.SHOWCASE_CHALLENGES) {
      const parsed = parseChallengeInput({ ...spec, startsOn: spec.startsOn ?? null, endsOn: spec.endsOn ?? null });
      expect(parsed, spec.title).toMatchObject({ ok: true });
      expect(spec.people).toContain(spec.by);
      expect(spec.people).toContain('hannah');
      expect(spec.people.every((key) => keys.has(key))).toBe(true);
      expect(new Set(spec.people).size).toBe(spec.people.length);
    }
    expect(new Set(data.SHOWCASE_CHALLENGES.map((c) => c.measure))).toEqual(new Set(CHALLENGE_MEASURES));
    // Running, starting next year, in its final count, and past it (settled by the seed)
    expect(new Set(data.SHOWCASE_CHALLENGES.map(status))).toEqual(new Set(['RUNNING', 'UPCOMING', 'FINAL_COUNT', 'ENDED']));
    expect(new Set(data.SHOWCASE_CHALLENGES.map((c) => c.by)).size).toBeGreaterThan(3);
    expect(new Set(data.SHOWCASE_CHALLENGES.map((c) => c.title)).size).toBe(data.SHOWCASE_CHALLENGES.length);
  });

  it('proves results and a list’s things with photos each person’s counting map has, taken in the dates', () => {
    for (const spec of data.SHOWCASE_CHALLENGES.filter((c) => c.proofs)) {
      for (const [key, proofs] of Object.entries(spec.proofs)) {
        expect(spec.people).toContain(key);
        const photos = photosOf(challengeHistory(key));
        for (const proof of proofs) {
          const photo = pickPhoto(photos, proof);
          expect(photo, `${spec.title}: ${key} ${JSON.stringify(proof)}`).toBeTruthy();
          expect(photo.takenAt.getTime()).toBeGreaterThanOrEqual(at(spec.startsOn));
          expect(photo.takenAt.getTime()).toBeLessThan(at(spec.endsOn) + DAY);
          if (spec.measure === 'CHECKLIST') expect(spec.items[proof.item]).toBeTruthy();
        }
        if (spec.measure === 'CHECKLIST') expect(new Set(proofs.map((p) => p.item)).size).toBe(proofs.length);
      }
    }
    // Each news names people in the challenge
    for (const spec of data.SHOWCASE_CHALLENGES.filter((c) => c.news)) {
      expect(Object.keys(spec.news.gains ?? {}).every((key) => spec.people.includes(key) && key !== 'hannah')).toBe(true);
    }
  });

  it('gives each friend years of travel, with 2026 in it', () => {
    for (const friend of data.FRIENDS) {
      const history = friend.history;
      expect(history.trips.filter((t) => t.status === 'COMPLETED').length, friend.key).toBeGreaterThanOrEqual(4);
      expect(history.trips.some((t) => t.status === 'PLANNED')).toBe(true);
      expect(photosOf(history).length).toBeGreaterThan(30);
      expect((history.capitals ?? []).length).toBeGreaterThan(10);
      expect((history.bucketList ?? []).some((b) => b.tick)).toBe(true);
      expect(history.visits.some((v) => v.status === 'LIVED')).toBe(true);
    }
    // Ben's challenges count the couple's map: it has flights for the flights challenges
    expect(data.COUPLE_MAP.history.trips.some((t) => t.flights?.length)).toBe(true);
  });

  it('shares trips and Vs groups that are there, between people who are', () => {
    for (const share of data.SHOWCASE_SHARING.trips) {
      expect(keys.has(share.on) && keys.has(share.with)).toBe(true);
      expect(ownHistory(share.on).trips.some((t) => t.key === share.trip), share.trip).toBe(true);
    }
    expect(data.SHOWCASE_SHARING.trips.some((s) => s.addToMap)).toBe(true);
    for (const group of data.SHOWCASE_VS_GROUPS) {
      expect(group.people).toContain(group.by);
      expect(group.people.every((key) => keys.has(key))).toBe(true);
      expect(group.people.length).toBeLessThanOrEqual(8);
    }
    expect(data.SHOWCASE_VS_GROUPS.some((g) => g.people.length === 2)).toBe(true);
    expect(data.FAMILY_MAP.history.trips.some((t) => t.key === data.SHOWCASE_TRAVEL_COPY.trip)).toBe(true);
  });

  it('has gifts, invites and print shop orders the site takes', () => {
    for (const gift of data.HANNAH_GIFTS) {
      expect(['REGULAR', 'PREMIUM']).toContain(gift.plan);
      if (gift.redeemedBy) expect(keys.has(gift.redeemedBy)).toBe(true);
    }
    expect([...data.HANNAH_INVITES.joined, ...data.HANNAH_INVITES.paid.map((p) => p.friend)].every((key) => keys.has(key))).toBe(true);
    for (const order of data.HANNAH_SHOP_ORDERS) {
      const product = SHOP_PRODUCTS.find((p) => p.key === order.productKey);
      expect(product?.variants.some((v) => v.size === order.size && (order.frame ? v.frame === order.frame : true)), order.productKey).toBe(true);
      expect(parseRecipient(order.recipient)).toMatchObject({ ok: true });
    }
  });
});

describe('the showcase’s photos', () => {
  const photos = photosOf(hannah);

  it('are about eight hundred on Hannah’s own map, the same every seed', () => {
    expect(photos.length).toBeGreaterThanOrEqual(750);
    expect(photos.length).toBeLessThanOrEqual(900);
    expect(photosOf(hannah).map((p) => [p.slug, p.takenAt.toISOString()])).toEqual(photos.map((p) => [p.slug, p.takenAt.toISOString()]));
  });

  it('are taken within their stop’s days, in its country, and uploaded after', () => {
    for (const [, history] of histories) {
      for (const photo of photosOf(history).filter((p) => p.trip)) {
        const stop = history.trips.find((t) => t.key === photo.trip).stops[photo.stopIndex];
        expect(photo.countryCode).toBe(stop.countryCode);
        expect(photo.takenAt.getTime()).toBeGreaterThanOrEqual(at(stop.arriveOn));
        expect(photo.takenAt.getTime()).toBeLessThan(at(stop.leaveOn) + DAY);
        expect(photo.uploadAt.getTime()).toBeGreaterThan(photo.takenAt.getTime());
      }
    }
    // The trip she's on now: nothing after the seed's own day
    expect(photos.filter((p) => p.trip === 'norway-2026').every((p) => p.takenAt < new Date('2026-12-20T00:00:00Z'))).toBe(true);
  });

  it('never repeat on the newest trips, which the pictures show', () => {
    for (const key of ['japan-2026', 'italy-2026', 'peru-2025']) {
      const shots = hannah.trips.find((t) => t.key === key).stops.flatMap((s) => (s.shots ?? []).map((shot) => readShot(shot).picture));
      expect(shots.length).toBeGreaterThan(5);
      expect(new Set(shots).size).toBe(shots.length);
    }
    // Nor do any of the newest trips' photos, and most are of people
    const recent = photos.filter((p) => p.trip === 'japan-2026' || p.trip === 'italy-2026');
    expect(new Set(recent.map((p) => p.slug)).size).toBe(recent.length);
    expect(recent.filter((p) => isPeoplePicture(p.slug)).length / recent.length).toBeGreaterThan(0.5);
  });

  it('every pick of a moment, One Shot, bucket list tick or pin finds a photo', () => {
    for (const [name, history] of histories) {
      const made = photosOf(history).filter((p) => !p.hidden);
      const finds = (pick) =>
        made.some((p) => (pick.landmark ? p.landmark === pick.landmark : true) && (pick.look ? p.look === pick.look : true) && (pick.picture ? p.slug === pick.picture : true) && (pick.trip ? p.trip === pick.trip : true));
      expect(picksOf(history).filter((pick) => !finds(pick)).map((pick) => `${name}: ${JSON.stringify(pick)}`)).toEqual([]);
    }
  });

  // The moments the country panels show in the promo pictures (24 Dec 2026, the user's wish: more
  // images in France's and Japan's moments): a full row of four, each a different picture
  it('gives France’s first trip and Japan’s blossom and temples a full row of four different photos', () => {
    const made = photosOf(hannah).filter((p) => !p.hidden);
    const slugOf = (pick) =>
      made.find((p) => (pick.landmark ? p.landmark === pick.landmark : true) && (pick.picture ? p.slug === pick.picture : true) && (pick.trip ? p.trip === pick.trip : true))?.slug;
    for (const title of ['My first trip abroad', 'Hanami in Ueno Park', 'Temples in kimono']) {
      const moment = hannah.moments.find((m) => m.title === title);
      const slugs = [moment.photos].flat().map(slugOf);
      expect(slugs, title).toHaveLength(4);
      expect(new Set(slugs).size, title).toBe(4);
    }
  });

  it('each picture is in assets/media, and the photos of people are named as the folder’s', () => {
    const postcards = new Set(fs.readdirSync(MEDIA_PICTURE_DIRS.postcard));
    const listed = fs.readdirSync(MEDIA_PICTURE_DIRS.landmark);
    for (const [, history] of histories) {
      const slugs = [...new Set(photosOf(history).map((p) => p.slug).filter((slug) => !isPeoplePicture(slug)))];
      expect(slugs.filter((slug) => !postcards.has(`${slug}-1200.webp`) && !listed.some((f) => f.startsWith(`${slug}-`) && f.endsWith('.webp')))).toEqual([]);
    }
    const people = [...showcasePeoplePictures()];
    expect(people.length).toBeGreaterThan(40);
    expect(people.filter((name) => !/^[a-z]+-[a-z]+-\d+$/.test(name))).toEqual([]);
  });
});

describe('the showcase’s signatures', () => {
  it('are paths the passport takes, the same for a name every time, and differ between names', () => {
    const names = ['Hannah', 'Ben', 'Joel', 'Claire'];
    for (const name of names) {
      expect(parseSignature(signatureFor(name)).value).toBe(signatureFor(name));
    }
    expect(new Set(names.map(signatureFor)).size).toBe(names.length);
  });
});

// 26 Dec 2026, the user's wish: "the lighter live version of Hannah". Her main map is the demo
// map, shared from the live site, so it shows no photo whose licence asks for a credit beside it.
describe('the demo map, Hannah’s main one', () => {
  const history = data.HANNAH_HISTORY;
  const planned = plannedHistoryPhotos({ trips: history.trips, loose: history.loosePhotos, seed: 2026 });
  const { photos, ticks } = keptHistoryPhotos(planned, onDemoMap);
  const licence = (slug) => LICENCES[LANDMARK_PHOTOS[slug][3]][0];
  const free = (slug) => ['Public domain', 'CC0'].includes(licence(slug));
  const landmarkPictures = new Set(planned.map((p) => p.slug).filter((slug) => !isPeoplePicture(slug)));

  it('keeps her photos of people, her free landmark pictures and the place pictures, and nothing else', () => {
    expect(data.HANNAH_FREE_PICTURES.every(free)).toBe(true);
    // Every free picture she has is kept, and each place picture stands in for one that needs a credit
    expect([...landmarkPictures].filter(free).sort()).toEqual([...data.HANNAH_FREE_PICTURES].sort());
    expect(data.SHOWCASE_PLACE_PICTURES.filter((slug) => !landmarkPictures.has(slug) || free(slug))).toEqual([]);
    expect(new Set(data.SHOWCASE_PLACE_PICTURES).size).toBe(data.SHOWCASE_PLACE_PICTURES.length);
    expect(photos.filter((p) => !isPeoplePicture(p.slug) && !free(p.slug) && !data.SHOWCASE_PLACE_PICTURES.includes(p.slug))).toEqual([]);
    expect(photos.length).toBeGreaterThan(300);
    expect(photos.length).toBeLessThan(450);
  });

  it('keeps a photo on every trip taken, the guess game whole and her first trip abroad’s row of four', () => {
    for (const trip of history.trips.filter((t) => t.status !== 'PLANNED')) expect(photos.some((p) => p.trip === trip.key), trip.key).toBe(true);
    for (const slug of history.guessGame.landmarks) expect(photos.some((p) => p.landmark === slug), slug).toBe(true);
    const first = history.moments.find((m) => m.title === 'My first trip abroad');
    expect(first.photos).toHaveLength(4);
    for (const pick of first.photos) expect(photos.some((p) => p.landmark === pick.landmark && p.trip === pick.trip), pick.landmark).toBe(true);
  });

  it('keeps every photo her moments, One Shots and bucket list show', () => {
    const picks = [
      ...history.moments.flatMap((m) => [m.photos].flat().map((pick) => ({ ...pick, of: m.title }))),
      ...(history.oneShots ?? []).flatMap((o) => [o.photos].flat().map((pick) => ({ trip: o.trip, ...pick, of: o.title }))),
      ...(history.bucketList ?? []).flatMap((b) => [b.tick?.photos].flat().map((pick) => ({ ...pick, of: b.title }))),
    ].filter((pick) => pick && (pick.picture || pick.landmark || pick.look));
    const kept = (pick) =>
      photos.some((p) => (pick.picture ? p.slug === pick.picture : true) && (pick.landmark ? p.landmark === pick.landmark : true) && (pick.look ? p.look === pick.look : true) && (pick.trip ? p.trip === pick.trip : true));
    expect(picks.filter((pick) => !kept(pick)).map((pick) => `${pick.of}: ${pick.picture ?? pick.landmark ?? pick.look}`)).toEqual([]);
  });

  it('ticks each landmark it leaves with no photo "been here", once, so the passport keeps it', () => {
    const keptAt = new Set(photos.map((p) => p.landmark).filter(Boolean));
    const leftOut = new Set(planned.map((p) => p.landmark).filter((slug) => slug && !keptAt.has(slug)));
    expect(leftOut.size).toBeGreaterThan(50);
    expect(ticks.map((t) => t.landmark).sort()).toEqual([...leftOut].sort());
    expect(ticks.every((t) => /^\d{4}-\d{2}-\d{2}$/.test(t.on))).toBe(true);
  });

  it('keeps every photo, and ticks nothing, when everything is kept', () => {
    expect(keptHistoryPhotos(planned, () => true)).toEqual({ photos: planned, ticks: [] });
  });

  it('with only some place pictures in, keeps those and ticks the landmarks of the ones still to come', () => {
    // The live site's first demo map (26 Dec 2026) had only Santorini's
    const keep = demoMapKeeps(['santorini']);
    const few = keptHistoryPhotos(planned, keep);
    expect(few.photos.every((p) => isPeoplePicture(p.slug) || data.HANNAH_FREE_PICTURES.includes(p.slug) || p.slug === 'santorini')).toBe(true);
    expect(few.photos.some((p) => p.slug === 'santorini')).toBe(true);
    const ticked = new Set(few.ticks.map((t) => t.landmark));
    // (a picture standing for something else, the northern lights, is at no landmark to tick)
    const waiting = data.SHOWCASE_PLACE_PICTURES.filter((slug) => slug !== 'santorini' && planned.some((p) => p.landmark === slug));
    expect(waiting.length).toBeGreaterThan(25);
    expect(waiting.filter((slug) => !few.photos.some((p) => p.landmark === slug) && !ticked.has(slug))).toEqual([]);
    expect(few.photos.length).toBeLessThan(photos.length);
    // The guess game's fill-ins, free pictures with a photo kept, cover the rounds still to come
    const fillIns = history.guessGame.fillIns;
    expect(fillIns.filter((slug) => !data.HANNAH_FREE_PICTURES.includes(slug) || !few.photos.some((p) => p.landmark === slug))).toEqual([]);
    expect(fillIns.length).toBeGreaterThanOrEqual(history.guessGame.landmarks.length - 1);
    // And all of them in is the whole demo map
    expect(keptHistoryPhotos(planned, demoMapKeeps(data.SHOWCASE_PLACE_PICTURES))).toEqual({ photos, ticks });
  });
});
