// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  MAX_SECONDS,
  MAX_VIDEO_PHOTOS,
  MIN_SECONDS,
  PASSPORT_COVER_SECONDS,
  PASSPORT_END_SECONDS,
  PASSPORT_MIN_PAGE_SECONDS,
  PASSPORT_OPEN_SECONDS,
  PASSPORT_PAGE_SECONDS,
  REVEAL_INTRO,
  REVEAL_OUTRO,
  REVEAL_STEP,
  SLIDE_END_SECONDS,
  SLIDE_INTRO_SECONDS,
  SLIDE_PHOTO_SECONDS,
  SLIDE_TITLE_SECONDS,
  STAMPS_A_PAGE,
  VIDEO_FPS,
  VIDEO_HEIGHT,
  VIDEO_KINDS,
  VIDEO_WIDTH,
  frameCount,
  passportPlan,
  progressOf,
  revealPlaces,
  revealStrings,
  revealTimeline,
  slideAt,
  slideshowPlan,
  spreadEvenly,
  videoFileName,
  videoKind,
  videoPhotos,
} from '@/utils/travelVideos/videoRules';

const visit = (countryCode, firstVisitedOn, extra = {}) => ({ countryCode, status: 'VISITED', firstVisitedOn, markedAt: null, ...extra });
const photo = (id, countryCode, takenAt, extra = {}) => ({ id, countryCode, takenAt, kind: 'PHOTO', displayUrl: `https://x/${id}.jpg`, ...extra });
const near = (a, b) => expect(Math.abs(a - b)).toBeLessThan(1e-9);

describe('the video’s size, kinds and file', () => {
  it('is a story, 1080 × 1920 at 30 frames a second, 10 to 30 seconds', () => {
    expect([VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, MIN_SECONDS, MAX_SECONDS]).toEqual([1080, 1920, 30, 10, 30]);
    expect(frameCount(3)).toBe(90);
    expect(frameCount(2.5, 30)).toBe(75);
    expect(frameCount(0)).toBe(1);
  });

  it('has three kinds, the reveal first, and an unknown one is the reveal', () => {
    expect(VIDEO_KINDS.map((k) => k.id)).toEqual(['reveal', 'slideshow', 'passport']);
    expect(videoKind('passport').name).toBe('Passport');
    expect(videoKind('nope').id).toBe('reveal');
  });

  it('names each file for its kind', () => {
    expect(videoFileName('reveal')).toBe('my-planet-view-map-reveal.mp4');
    expect(videoFileName('slideshow')).toBe('my-planet-view-photos.mp4');
    expect(videoFileName('passport', 'webm')).toBe('my-planet-view-passport.webm');
    expect(videoFileName('other')).toBe('my-planet-view-video.mp4');
  });

  it('says how far through a part a moment is', () => {
    expect(progressOf(1, 2, 1)).toBe(0);
    expect(progressOf(2.5, 2, 1)).toBe(0.5);
    expect(progressOf(9, 2, 1)).toBe(1);
    expect(progressOf(2, 2, 0)).toBe(1);
    expect(progressOf(1.9, 2, 0)).toBe(0);
  });
});

describe('revealPlaces: the places in the order first visited', () => {
  it('orders the map’s visits by their first visit, with the running count and the year', () => {
    const places = revealPlaces([visit('FR', '2014-06-01'), visit('GB', '1990-01-14', { status: 'LIVED' }), visit('JP', '2019-04-02'), visit('US', '2014-03-09')]);
    expect(places.map((p) => p.code)).toEqual(['GB', 'US', 'FR', 'JP']);
    expect(places.map((p) => p.count)).toEqual([1, 2, 3, 4]);
    expect(places.map((p) => p.year)).toEqual([1990, 2014, 2014, 2019]);
    expect(places[0].status).toBe('LIVED');
  });

  it('leaves out wishes and places that aren’t on the map', () => {
    const places = revealPlaces([visit('FR', '2014-06-01'), visit('PE', null, { status: 'WANT_TO_GO' }), visit('ZZ', '2001-01-01')]);
    expect(places.map((p) => p.code)).toEqual(['FR']);
  });

  it('puts a place with no day by the day it was marked, then in the order marked', () => {
    const places = revealPlaces([
      visit('IT', null, { markedAt: '2025-08-01T10:00:00Z' }),
      visit('ES', '2016-05-01'),
      visit('PT', null, { markedAt: '2025-08-01T09:00:00Z' }),
    ]);
    expect(places.map((p) => p.code)).toEqual(['ES', 'PT', 'IT']);
    expect(places.find((p) => p.code === 'IT').year).toBeNull();
  });

  it('counts as the map’s stats do: a region, Antarctica and a pole never, the UK’s nations each', () => {
    const places = revealPlaces([visit('ID', '2023-01-01'), visit('XB', '2023-01-02'), visit('AQ', '2024-01-01'), visit('XS', '2024-01-02')]);
    expect(places.map((p) => [p.code, p.count])).toEqual([['ID', 1], ['XB', 1], ['AQ', 1], ['XS', 1]]);
    const split = revealPlaces([visit('XE', '1990-01-01'), visit('XC', '2000-01-01'), visit('FR', '2001-01-01')], { splitUk: true });
    expect(split.map((p) => p.count)).toEqual([1, 2, 3]);
    const unsplit = revealPlaces([visit('GB', '1990-01-01'), visit('FR', '2001-01-01')]);
    expect(unsplit.map((p) => p.count)).toEqual([1, 2]);
  });

  it('is empty with no visits', () => {
    expect(revealPlaces(null)).toEqual([]);
  });
});

describe('revealTimeline: when each place is reached', () => {
  const places = (n) => Array.from({ length: n }, (_, i) => ({ code: `C${i}`, count: i + 1, year: null, status: 'VISITED' }));

  it('gives each place a second after the intro, then holds the total', () => {
    const timeline = revealTimeline(places(12));
    expect(timeline.seconds).toBe(REVEAL_INTRO + 12 * REVEAL_STEP + REVEAL_OUTRO);
    expect(timeline.intro).toBe(REVEAL_INTRO);
    expect(timeline.outroAt).toBe(timeline.seconds - REVEAL_OUTRO);
    near(timeline.step, 1);
    expect(timeline.events.map((e) => e.at)).toEqual(Array.from({ length: 12 }, (_, i) => REVEAL_INTRO + i));
    expect(timeline.events[3]).toMatchObject({ code: 'C3', count: 4 });
  });

  it('is never under 10 seconds or over 30', () => {
    expect(revealTimeline(places(2)).seconds).toBe(MIN_SECONDS);
    const long = revealTimeline(places(80));
    expect(long.seconds).toBe(MAX_SECONDS);
    expect(long.events.at(-1).at).toBeLessThan(long.outroAt);
    near(long.step, (MAX_SECONDS - REVEAL_INTRO - REVEAL_OUTRO) / 80);
  });

  it('fits a length asked for, the intro and the total shrinking with it', () => {
    const short = revealTimeline(places(5), { seconds: 3 });
    expect(short.seconds).toBe(3);
    near(short.intro, 0.3);
    near(short.outroAt, 2.4);
    expect(short.events.every((e) => e.at >= short.intro && e.at < short.outroAt)).toBe(true);
  });

  it('has nothing to reach with no places', () => {
    expect(revealTimeline([])).toMatchObject({ seconds: MIN_SECONDS, step: 0, events: [] });
  });
});

describe('revealStrings: strings drawn as their second end is reached', () => {
  const timeline = revealTimeline(revealPlaces([visit('GB', '1990-01-01'), visit('FR', '2014-01-01'), visit('ES', '2016-01-01')]));
  const atOf = (code) => timeline.events.find((e) => e.code === code).at;

  it('draws each from the end reached first, when the other is reached', () => {
    const strings = revealStrings([{ from: 'FR', to: 'GB' }, { from: 'ES', to: 'FR', kind: 'VISITED' }], timeline);
    expect(strings).toEqual([
      { from: 'GB', to: 'FR', at: atOf('FR') },
      { from: 'FR', to: 'ES', at: atOf('ES') },
    ]);
  });

  it('leaves out planned strings and strings to a place not reached', () => {
    expect(revealStrings([{ from: 'ES', to: 'GB', kind: 'PLANNED' }, { from: 'FR', to: 'JP' }], timeline)).toEqual([]);
    expect(revealStrings(null, timeline)).toEqual([]);
  });
});

describe('videoPhotos and spreadEvenly', () => {
  it('never shows a hidden photo, a video or one with no picture', () => {
    const photos = [
      photo('a', 'FR', '2020-01-01'),
      photo('b', 'FR', '2020-01-02', { hidden: true }),
      photo('c', 'FR', '2020-01-03', { kind: 'VIDEO' }),
      photo('d', 'FR', '2020-01-04', { displayUrl: null, thumbUrl: null }),
      photo('e', 'FR', '2020-01-05', { displayUrl: null, thumbUrl: 'https://x/e-thumb.jpg', kind: undefined }),
      null,
    ];
    expect(videoPhotos(photos).map((p) => p.id)).toEqual(['a', 'e']);
    expect(videoPhotos(undefined)).toEqual([]);
  });

  it('spreads a few evenly through a list, its first and last among them', () => {
    const list = [1, 2, 3, 4, 5, 6, 7, 8, 9];
    expect(spreadEvenly(list, 3)).toEqual([1, 5, 9]);
    expect(spreadEvenly(list, 1)).toEqual([1]);
    expect(spreadEvenly(list, 0)).toEqual([]);
    expect(spreadEvenly(list, 20)).toEqual(list);
  });
});

describe('slideshowPlan: the photos in the order taken, a poster before each country', () => {
  const trip = [photo('p1', 'GB', '2019-01-01'), photo('p2', 'FR', '2020-01-01'), photo('p3', 'FR', '2020-01-02'), photo('p4', 'IT', '2021-01-01')];

  it('puts a title card before each change of country, with an intro and an end card', () => {
    const plan = slideshowPlan(trip);
    expect(plan.slides.map((s) => (s.kind === 'photo' ? s.photo.id : s.kind === 'title' ? `title:${s.countryCode}` : s.kind))).toEqual([
      'intro', 'title:GB', 'p1', 'title:FR', 'p2', 'p3', 'title:IT', 'p4', 'end',
    ]);
    expect(plan.countries).toBe(3);
    const natural = SLIDE_INTRO_SECONDS + 3 * SLIDE_TITLE_SECONDS + 4 * SLIDE_PHOTO_SECONDS + SLIDE_END_SECONDS;
    expect(plan.seconds).toBe(natural);
    near(plan.slides[1].at, SLIDE_INTRO_SECONDS);
    near(plan.slides.at(-1).at + plan.slides.at(-1).seconds, plan.seconds);
  });

  it('leaves out hidden photos and videos', () => {
    const plan = slideshowPlan([...trip, photo('h', 'JP', '2022-01-01', { hidden: true }), photo('v', 'JP', '2022-01-02', { kind: 'VIDEO' })]);
    expect(plan.photos.map((p) => p.id)).toEqual(['p1', 'p2', 'p3', 'p4']);
    expect(plan.slides.some((s) => s.countryCode === 'JP')).toBe(false);
  });

  it('stretches a short show to 10 seconds, every slide in step', () => {
    const plan = slideshowPlan([photo('p1', 'FR', '2020-01-01')]);
    expect(plan.seconds).toBe(MIN_SECONDS);
    const natural = SLIDE_INTRO_SECONDS + SLIDE_TITLE_SECONDS + SLIDE_PHOTO_SECONDS + SLIDE_END_SECONDS;
    near(plan.slides[0].seconds, (SLIDE_INTRO_SECONDS * MIN_SECONDS) / natural);
  });

  it('takes at most ten photos spread through them, fewer while it would run past 30 seconds', () => {
    const many = Array.from({ length: 40 }, (_, i) => photo(`m${i}`, ['FR', 'IT', 'ES', 'PT', 'DE'][i % 5], `2020-01-${String((i % 28) + 1).padStart(2, '0')}`));
    const plan = slideshowPlan(many);
    expect(plan.photos.length).toBeLessThanOrEqual(MAX_VIDEO_PHOTOS);
    expect(plan.photos[0].id).toBe('m0');
    expect(plan.seconds).toBeLessThanOrEqual(MAX_SECONDS);
    const sameCountry = Array.from({ length: 40 }, (_, i) => photo(`s${i}`, 'FR', '2020-01-01'));
    // Ten of one country would run 31.5 seconds: nine fit
    const oneCountry = slideshowPlan(sameCountry);
    expect(oneCountry.photos).toHaveLength(9);
    expect(oneCountry.seconds).toBe(SLIDE_INTRO_SECONDS + SLIDE_TITLE_SECONDS + 9 * SLIDE_PHOTO_SECONDS + SLIDE_END_SECONDS);
    const few = Array.from({ length: 40 }, (_, i) => photo(`f${i}`, 'FR', '2020-01-01'));
    expect(slideshowPlan(few, { max: 4 }).photos).toHaveLength(4);
  });

  it('fits a length asked for', () => {
    const plan = slideshowPlan(trip, { seconds: 3 });
    expect(plan.seconds).toBe(3);
    near(plan.slides.reduce((sum, s) => sum + s.seconds, 0), 3);
  });

  it('finds the slide showing at a moment, and the one before it', () => {
    const { slides } = slideshowPlan(trip);
    expect(slideAt(slides, 0)).toMatchObject({ index: 0, previous: null });
    const third = slideAt(slides, slides[2].at + 0.01);
    expect(third.index).toBe(2);
    expect(third.previous).toBe(slides[1]);
    expect(slideAt(slides, 999).slide.kind).toBe('end');
  });
});

describe('passportPlan: the passport flicked through', () => {
  const stamp = (id) => ({ landmarkId: id, name: `Landmark ${id}`, stampedOn: '2020-01-01' });
  const page = (countryCode, stamps = 0) => ({ countryCode, status: 'VISITED', enteredOn: '2020-01-01', stamps: Array.from({ length: stamps }, (_, i) => stamp(`${countryCode}${i}`)) });

  it('gives the cover, its opening, a page each and the totals their time', () => {
    const plan = passportPlan({ pages: [page('GB'), page('FR', 2), page('IT', 6)] });
    const fixed = PASSPORT_COVER_SECONDS + PASSPORT_OPEN_SECONDS + PASSPORT_END_SECONDS;
    expect(plan.seconds).toBe(Math.max(MIN_SECONDS, fixed + 3 * PASSPORT_PAGE_SECONDS));
    expect(plan.cover).toEqual({ at: 0, seconds: PASSPORT_COVER_SECONDS });
    expect(plan.open).toEqual({ at: PASSPORT_COVER_SECONDS, seconds: PASSPORT_OPEN_SECONDS });
    expect(plan.end.at).toBe(plan.seconds - PASSPORT_END_SECONDS);
    expect(plan.pages.map((p) => p.page.countryCode)).toEqual(['GB', 'FR', 'IT']);
    near(plan.pages[0].at, PASSPORT_COVER_SECONDS + PASSPORT_OPEN_SECONDS);
    near(plan.pages[2].at + plan.pages[2].seconds, plan.end.at);
    expect(plan.hidden).toBe(0);
  });

  it('lands the entry stamp first, then up to four landmark stamps, then turns the page', () => {
    const plan = passportPlan({ pages: [page('IT', 6)] });
    const [italy] = plan.pages;
    expect(italy.stamps).toHaveLength(STAMPS_A_PAGE);
    expect(italy.more).toBe(2);
    const times = [italy.entryAt, ...italy.stamps.map((s) => s.at), italy.turnAt];
    expect(times).toEqual([...times].sort((a, b) => a - b));
    expect(italy.entryAt).toBeGreaterThan(italy.at);
    expect(italy.turnAt).toBeLessThan(italy.at + italy.seconds);
  });

  it('leaves out pages with no status or stamps', () => {
    const plan = passportPlan({ pages: [page('GB'), { countryCode: 'FR', status: null, stamps: [] }] });
    expect(plan.pages.map((p) => p.page.countryCode)).toEqual(['GB']);
  });

  it('turns faster for a long passport, never past 30 seconds, counting the pages left out', () => {
    const pages = Array.from({ length: 60 }, (_, i) => page(`P${i}`));
    const plan = passportPlan({ pages });
    expect(plan.seconds).toBe(MAX_SECONDS);
    expect(plan.pages[0].seconds).toBeGreaterThanOrEqual(PASSPORT_MIN_PAGE_SECONDS);
    expect(plan.pages.length + plan.hidden).toBe(60);
    expect(plan.hidden).toBeGreaterThan(0);
  });

  it('fits a length asked for, shrinking the cover and the totals', () => {
    const plan = passportPlan({ pages: [page('GB'), page('FR')] }, { seconds: 3 });
    expect(plan.seconds).toBe(3);
    expect(plan.pages).toHaveLength(2);
    near(plan.cover.seconds + plan.open.seconds + plan.end.seconds, 1.2);
    near(plan.pages[1].at + plan.pages[1].seconds, plan.end.at);
  });

  it('is the cover and the totals alone with no pages', () => {
    const plan = passportPlan(null);
    expect(plan.pages).toEqual([]);
    expect(plan.seconds).toBe(MIN_SECONDS);
  });
});
