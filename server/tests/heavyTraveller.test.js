// The heavy traveller's history (prisma/seed/data/heavyTraveller.js) and the photos the seed
// makes from it (prisma/seed/heavyTraveller.js): everything it names is real, every photo
// falls in its trip's days, and every picture is there.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it, vi } from 'vitest';

vi.mock('../src/prisma.js', () => ({ prisma: {} }));

const { HEAVY_PICTURE_DIRS, plannedPhotos, webpSize } = await import('../prisma/seed/heavyTraveller.js');
const { picturesFinder, thumbnailOf } = await import('../prisma/seed/travelHistory.js');
const data = await import('../prisma/seed/data/heavyTraveller.js');
const { LANDMARKS } = await import('../prisma/seed/data/landmarks.js');
const { UNESCO_LANDMARKS } = await import('../prisma/seed/data/landmarksUnesco.js');
const { COUNTRIES } = await import('../prisma/seed/data/countries.js');
const { slugify } = await import('../src/utils/slug.js');
const { isOneShotKey, ONE_SHOT_BY_KEY } = await import('../src/utils/constants/oneShots.js');
const { isMomentKind } = await import('../src/utils/constants/momentKinds.js');
const { REGION_KEYS } = await import('../src/utils/constants/regions.js');
const { POSTCARD_STYLES } = await import('../src/utils/postcards.js');
const { SHOW_SECONDS } = await import('../src/utils/photoShows.js');

const read = (file) => JSON.parse(fs.readFileSync(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../src/data', file), 'utf8'));
const airports = read('airports.json');
const capitals = read('capitals.json');
const subdivisions = read('subdivisions.json');

const landmarkSlugs = new Set([...LANDMARKS, ...UNESCO_LANDMARKS].map((l) => slugify(l.name)));
const countryCodes = new Set(COUNTRIES.map((c) => c.code));
const tripKeys = new Set(data.HEAVY_TRIPS.map((t) => t.key));
const at = (iso) => new Date(`${iso}T00:00:00.000Z`).getTime();

describe('the heavy traveller’s history', () => {
  it('names only real landmarks, places, airports, capitals and states', () => {
    const named = [
      ...data.HEAVY_TRIPS.flatMap((t) => t.stops.flatMap((s) => [s.landmark, s.look, ...(s.sights ?? [])])),
      ...data.HEAVY_LOOSE_PHOTOS.flatMap((l) => [l.landmark, l.look]),
      ...data.HEAVY_TICKS.map((t) => t.landmark),
      ...data.HEAVY_MOMENTS.flatMap((m) => [m.landmark, m.photos?.landmark, m.photos?.look]),
      ...data.HEAVY_BUCKET_LIST.flatMap((b) => [b.landmark, b.tick?.photos?.landmark, b.tick?.photos?.look]),
      ...data.HEAVY_ONE_SHOTS.flatMap((s) => [s.photos?.landmark, s.photos?.look]),
      ...data.HEAVY_POSTCARDS.map((p) => p.landmark),
      ...data.HEAVY_GUESS_GAME.landmarks,
    ].filter(Boolean);
    expect(named.filter((slug) => !landmarkSlugs.has(slug))).toEqual([]);

    const places = [
      ...data.HEAVY_TRIPS.flatMap((t) => t.stops.map((s) => s.countryCode)),
      ...data.HEAVY_LOOSE_PHOTOS.map((l) => l.countryCode).filter(Boolean),
      ...data.HEAVY_VISITS.map((v) => v.countryCode),
      ...data.HEAVY_MOMENTS.map((m) => m.countryCode),
      ...data.HEAVY_ONE_SHOTS.map((s) => s.countryCode),
      ...data.HEAVY_PINS.map((p) => p.countryCode),
    ];
    expect(places.filter((code) => !countryCodes.has(code))).toEqual([]);

    const flights = data.HEAVY_TRIPS.flatMap((t) => t.flights ?? []);
    expect(flights.flatMap(([from, to]) => [from, to]).filter((code) => !airports[code])).toEqual([]);
    expect(data.HEAVY_CAPITALS.filter((name) => !capitals.some((c) => c.name === name))).toEqual([]);
    expect(Object.values(data.HEAVY_STATES).flat().filter((code) => !subdivisions[code])).toEqual([]);
  });

  it('keeps to the site’s own lists: One Shots, moment kinds, regions, styles, seconds', () => {
    expect(data.HEAVY_ONE_SHOTS.filter((s) => !isOneShotKey(s.itemKey)).map((s) => s.itemKey)).toEqual([]);
    expect(new Set(data.HEAVY_ONE_SHOTS.map((s) => s.itemKey)).size).toBe(data.HEAVY_ONE_SHOTS.length);
    // A tick's photo stands in for the item's picture, and the seed's photos are the landmarks':
    // never one on an animal, and never one photo on two items (24 Dec 2026: the lion and the
    // leopard both showed the Maasai Mara from the air)
    const withPhotos = data.HEAVY_ONE_SHOTS.filter((s) => s.photos);
    expect(withPhotos.filter((s) => ONE_SHOT_BY_KEY.get(s.itemKey)?.list === 'WILDLIFE').map((s) => s.itemKey)).toEqual([]);
    const picked = withPhotos.map((s) => `${s.trip}:${s.photos.landmark ?? s.photos.look}`);
    expect(new Set(picked).size).toBe(picked.length);
    expect(data.HEAVY_MOMENTS.filter((m) => !isMomentKind(m.kind))).toEqual([]);
    expect(data.HEAVY_GOALS.filter((g) => g.region && !REGION_KEYS.includes(g.region))).toEqual([]);
    expect(data.HEAVY_POSTCARDS.every((p) => POSTCARD_STYLES.includes(p.style) && p.message.length <= 400)).toBe(true);
    expect(data.HEAVY_SHOWS.every((s) => SHOW_SECONDS.includes(s.seconds))).toBe(true);
    // Everything on a trip names one that's there
    const onTrips = [...data.HEAVY_MOMENTS, ...data.HEAVY_ONE_SHOTS, ...data.HEAVY_BUCKET_LIST.map((b) => b.tick).filter(Boolean)].map((x) => x.trip).filter(Boolean);
    expect(onTrips.filter((key) => !tripKeys.has(key))).toEqual([]);
  });

  it('has several trips to one country, every kind of trip, and lots of places', () => {
    const tripsTo = (code) => data.HEAVY_TRIPS.filter((t) => t.status !== 'PLANNED' && t.stops.some((s) => s.countryCode === code)).length;
    expect(tripsTo('VN')).toBe(3);
    expect(tripsTo('FR')).toBe(4);
    expect(tripsTo('JP')).toBe(2);
    expect(new Set(data.HEAVY_TRIPS.map((t) => t.status))).toEqual(new Set(['COMPLETED', 'ACTIVE', 'PLANNED']));
    // A planned trip with no days, and one with only the day it starts
    expect(data.HEAVY_TRIPS.some((t) => t.status === 'PLANNED' && !t.startDate && !t.endDate)).toBe(true);
    expect(data.HEAVY_TRIPS.some((t) => t.startDate && !t.endDate)).toBe(true);
    const places = new Set([...data.HEAVY_TRIPS.filter((t) => t.status !== 'PLANNED').flatMap((t) => t.stops.map((s) => s.countryCode)), ...data.HEAVY_LOOSE_PHOTOS.map((l) => l.countryCode).filter(Boolean), ...data.HEAVY_VISITS.filter((v) => v.status !== 'WANT_TO_GO').map((v) => v.countryCode)]);
    expect(places.size).toBeGreaterThanOrEqual(45);
  });

  it('flies within each trip’s days, and each stop keeps within them', () => {
    for (const trip of data.HEAVY_TRIPS.filter((t) => t.startDate && t.endDate)) {
      for (const [, , on] of trip.flights ?? []) {
        // A flight home may land the day after
        expect(at(on)).toBeGreaterThanOrEqual(at(trip.startDate));
        expect(at(on)).toBeLessThanOrEqual(at(trip.endDate) + 24 * 60 * 60 * 1000);
      }
      for (const stop of trip.stops) {
        expect(at(stop.arriveOn)).toBeGreaterThanOrEqual(at(trip.startDate));
        expect(at(stop.leaveOn)).toBeLessThanOrEqual(at(trip.endDate));
      }
    }
  });
});

describe('the heavy traveller’s photos', () => {
  const photos = plannedPhotos();

  it('are hundreds, the same every seed', () => {
    expect(photos.length).toBeGreaterThan(700);
    expect(plannedPhotos().map((p) => [p.slug, p.takenAt.toISOString()])).toEqual(photos.map((p) => [p.slug, p.takenAt.toISOString()]));
  });

  it('are taken within their trip’s stop days, in that stop’s country, and uploaded after', () => {
    for (const photo of photos.filter((p) => p.trip)) {
      const trip = data.HEAVY_TRIPS.find((t) => t.key === photo.trip);
      const stop = trip.stops[photo.stopIndex];
      expect(photo.countryCode).toBe(stop.countryCode);
      expect(photo.takenAt.getTime()).toBeGreaterThanOrEqual(at(stop.arriveOn));
      expect(photo.takenAt.getTime()).toBeLessThan(at(stop.leaveOn) + 24 * 60 * 60 * 1000);
      expect(photo.uploadAt.getTime()).toBeGreaterThan(photo.takenAt.getTime());
    }
    // None on a planned trip, none in the active trip's days still to come
    expect(photos.some((p) => data.HEAVY_TRIPS.find((t) => t.key === p.trip)?.status === 'PLANNED')).toBe(false);
    expect(photos.filter((p) => p.trip === 'christmas-2026').every((p) => p.takenAt < new Date('2026-12-15T00:00:00Z'))).toBe(true);
  });

  it('include photos on no trip, unplaced ones, hidden ones and ones left to confirm', () => {
    expect(photos.filter((p) => !p.trip).length).toBeGreaterThan(40);
    expect(photos.filter((p) => !p.countryCode)).toHaveLength(4);
    expect(photos.filter((p) => p.hidden)).toHaveLength(data.HEAVY_TRIPS.filter((t) => t.hidden).length);
    expect(photos.some((p) => p.unconfirmed)).toBe(true);
    // A photo with a position is taken at a landmark; one without has a picture to show
    expect(photos.every((p) => (p.landmark ? !p.look : p.look))).toBe(true);
  });

  it('each has a picture in assets/media, its thumbnail no wider than the display copy', () => {
    const postcards = new Set(fs.readdirSync(HEAVY_PICTURE_DIRS.postcard));
    const listed = fs.readdirSync(HEAVY_PICTURE_DIRS.landmark);
    const slugs = [...new Set(photos.map((p) => p.slug))];
    const missing = slugs.filter((slug) => !postcards.has(`${slug}-1200.webp`) && !listed.some((f) => f.startsWith(`${slug}-`) && f.endsWith('.webp')));
    expect(missing).toEqual([]);
    const size = webpSize(fs.readFileSync(path.join(HEAVY_PICTURE_DIRS.postcard, 'ha-long-bay-1200.webp')));
    expect(size).toEqual({ width: 1200, height: 800 });
  });
});

// 21 Dec 2026, the user's report: the viewers showed the thumbnail, the landmark list's photo (a
// different crop and shape), round the postcard photo
describe('the seeded photos’ thumbnails', () => {
  const shape = ({ width, height }) => width / height;

  it('are the display copy made small, as an upload’s are: its shape, 400 pixels at most', async () => {
    const pictures = await picturesFinder(HEAVY_PICTURE_DIRS);
    // A postcard photo (3:2) whose landmark-list photo is 4:3, and a landmark with only its list photo
    for (const slug of ['ha-long-bay', 'imperial-citadel-of-thang-long']) {
      const { thumb, display } = await pictures(slug);
      expect(Math.max(thumb.width, thumb.height)).toBe(400);
      expect(Math.abs(shape(thumb) - shape(display)) / shape(display)).toBeLessThan(0.01);
      // A real WebP of the size it says
      expect(webpSize(thumb.body)).toEqual({ width: thumb.width, height: thumb.height });
    }
    expect((await pictures('ha-long-bay')).display).toMatchObject({ width: 1200, height: 800 });
  });

  // 26 Dec 2026: the showcase's demo map has its own pictures of some landmarks
  it('takes a landmark’s place picture, when there is one, over its Commons one', async () => {
    const { default: sharp } = await import('sharp');
    const places = fs.mkdtempSync(path.join(os.tmpdir(), 'places-'));
    const webp = (width, height) => sharp({ create: { width, height, channels: 3, background: '#336699' } }).webp().toBuffer();
    fs.writeFileSync(path.join(places, 'ha-long-bay-display.webp'), await webp(1600, 900));
    fs.writeFileSync(path.join(places, 'ha-long-bay-thumb.webp'), await webp(400, 225));
    // A display copy with no thumbnail beside it isn't one
    fs.writeFileSync(path.join(places, 'imperial-citadel-of-thang-long-display.webp'), await webp(1600, 900));
    const pictures = await picturesFinder({ ...HEAVY_PICTURE_DIRS, places });
    expect(await pictures('ha-long-bay')).toMatchObject({ display: { width: 1600, height: 900 }, thumb: { width: 400, height: 225 } });
    expect((await pictures('imperial-citadel-of-thang-long')).display.width).not.toBe(1600);
    fs.rmSync(places, { recursive: true, force: true });
  });

  it('never enlarges a small picture', async () => {
    const { default: sharp } = await import('sharp');
    const body = await sharp({ create: { width: 120, height: 80, channels: 3, background: '#336699' } }).webp().toBuffer();
    expect(await thumbnailOf({ body })).toMatchObject({ width: 120, height: 80 });
  });
});

describe('webpSize', () => {
  it('reads each kind of WebP header, and nothing else', () => {
    const riff = (chunk, body) => Buffer.concat([Buffer.from('RIFF'), Buffer.alloc(4), Buffer.from('WEBP'), Buffer.from(chunk), body]);
    // VP8X: 24-bit width and height less one, at bytes 24 and 27
    const vp8x = Buffer.alloc(14);
    vp8x.writeUIntLE(639, 8, 3);
    vp8x.writeUIntLE(479, 11, 3);
    expect(webpSize(riff('VP8X', vp8x))).toEqual({ width: 640, height: 480 });
    // VP8L: 14 bits each, less one, after the signature byte at 20
    const vp8l = Buffer.alloc(14);
    vp8l.writeUInt8(0x2f, 4);
    vp8l.writeUInt32LE(((300 - 1) & 0x3fff) | (((200 - 1) & 0x3fff) << 14), 5);
    expect(webpSize(riff('VP8L', vp8l))).toEqual({ width: 300, height: 200 });
    // VP8: 14-bit width and height at bytes 26 and 28
    const vp8 = Buffer.alloc(14);
    vp8.writeUInt16LE(480, 10);
    vp8.writeUInt16LE(320, 12);
    expect(webpSize(riff('VP8 ', vp8))).toEqual({ width: 480, height: 320 });
    expect(webpSize(Buffer.from('not a picture at all, not even close'))).toBeNull();
  });
});
