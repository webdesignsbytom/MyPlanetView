import { beforeEach, describe, expect, it, vi } from 'vitest';
import { STORY_NAMES, drawRecapStories, drawRecapStory, storyFileName } from '@/utils/recap/recapStories';
import { recapSlides } from '@/utils/recap/recap';
import { cardLayout } from '@/utils/shareCard/drawShareCard';
import { SHARE_CARD_ATLAS as A, SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { FakePath2D, fakeContext, fillsOf, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

// "Your year in travel" as stories (10 Dec 2026, job 7): one 9:16 picture a slide, its words
// clear of a story's top and bottom bands

let contexts;
beforeEach(() => {
  contexts = [];
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
  vi.spyOn(HTMLCanvasElement.prototype, 'toBlob').mockImplementation((callback, type) => callback(new Blob(['png'], { type })));
});

const STORY = cardLayout('story');
const MAP = { name: 'Charlie & Alex’s travels', splitUk: true };
const landmark = (i, countryCode = 'IT') => ({ id: `l${i}`, name: `Landmark number ${i}`, countryCode });
const trip = (i) => ({ id: `t${i}`, title: `Trip number ${i}`, status: 'COMPLETED', startDate: `2025-0${(i % 9) + 1}-01`, endDate: `2025-0${(i % 9) + 1}-12` });
const year = (extra = {}) => ({
  year: 2025,
  from: '2025-01-01',
  to: '2025-12-31',
  places: ['FR', 'IT'],
  countries: 2,
  newCountries: ['IT'],
  specialPlaces: 0,
  continents: 1,
  photos: 4,
  videos: 0,
  photoCountries: ['FR', 'IT'],
  topCountries: [
    { countryCode: 'FR', photos: 3 },
    { countryCode: 'IT', photos: 1 },
  ],
  moments: 1,
  trips: [{ id: 't1', title: 'Italian summer', status: 'COMPLETED', startDate: '2025-07-01', endDate: '2025-07-14' }],
  stamps: { count: 2, landmarks: [{ id: 'l1', name: 'Colosseum', countryCode: 'IT' }, { id: 'l2', name: 'Eiffel Tower', countryCode: 'FR' }] },
  ...extra,
});
// A full year: long lists everywhere, Antarctica, a long name
const busy = () =>
  year({
    places: ['FR', 'IT', 'DE', 'ES', 'PT', 'GR', 'TR', 'EG', 'MA', 'KE', 'TZ', 'ZA', 'IN', 'TH', 'VN', 'AU', 'NZ', 'BR', 'AR', 'CL', 'PE', 'MX', 'US', 'CA', 'AQ', 'XS'],
    countries: 24,
    newCountries: ['KE', 'TZ', 'ZA', 'IN', 'TH', 'VN', 'AU', 'NZ', 'BR', 'AR', 'CL', 'PE'],
    specialPlaces: 2,
    continents: 7,
    photos: 12345,
    videos: 12,
    topCountries: [
      { countryCode: 'FR', photos: 5000 },
      { countryCode: 'ZA', photos: 400 },
      { countryCode: 'NZ', photos: 2 },
    ],
    moments: 40,
    trips: Array.from({ length: 14 }, (_, i) => trip(i)),
    stamps: { count: 30, landmarks: Array.from({ length: 12 }, (_, i) => landmark(i)) },
  });
const storyContexts = () => contexts.filter((ctx) => ctx.canvas.height === STORY.height);

describe('names and files', () => {
  it('names every slide a story can be (the year in numbers has none: the card carries them)', () => {
    expect(recapSlides(year())).toContain('stats');
    for (const kind of recapSlides(year()).filter((k) => k !== 'stats')) expect(STORY_NAMES[kind], kind).toBeTruthy();
  });

  it('numbers each story after the year card’s file', () => {
    expect(storyFileName('my-planet-view-2025.png', 0)).toBe('my-planet-view-2025-story-1.png');
    expect(storyFileName('my-planet-view-at-34.png', 5)).toBe('my-planet-view-at-34-story-6.png');
    expect(storyFileName(undefined, 1)).toBe('my-planet-view-story-2.png');
  });
});

describe('drawRecapStories', () => {
  it('draws one 1080 × 1920 picture a slide, in the slides’ order, each named and described', async () => {
    const stories = await drawRecapStories({ recap: year(), map: MAP });
    expect(stories.map((story) => story.kind)).toEqual(['cover', 'places', 'photos', 'stamps', 'trips', 'share']);
    expect(stories.map((story) => story.fileName)).toEqual([1, 2, 3, 4, 5, 6].map((n) => `my-planet-view-2025-story-${n}.png`));
    expect(stories.map((story) => story.label)).toEqual(['the cover', 'the places', 'the photos', 'the landmarks stamped', 'the trips and moments', 'the year’s card']);
    for (const story of stories) expect(story.blob.type).toBe('image/png');
    expect(storyContexts()).toHaveLength(6);
    for (const ctx of storyContexts()) expect([ctx.canvas.width, ctx.canvas.height]).toEqual([1080, 1920]);
  });

  it('draws only the slides with something to show', async () => {
    const stories = await drawRecapStories({ recap: year({ places: [], countries: 0, newCountries: [], stamps: { count: 0, landmarks: [] }, trips: [], moments: 0 }), map: MAP });
    expect(stories.map((story) => story.kind)).toEqual(['cover', 'photos', 'share']);
  });

  it('keeps every word of every story out of the bands, on a busy year', async () => {
    await drawRecapStories({ recap: busy(), map: { ...MAP, name: 'The longest name anybody ever gave a travel map of the world' } });
    const drawn = storyContexts();
    expect(drawn).toHaveLength(6);
    drawn.forEach((ctx, i) => expect(wordsInBands(ctx, STORY), `story ${i + 1}`).toEqual([]));
  });

  it('keeps a close-up’s and a birthday’s words out of the bands too', async () => {
    await drawRecapStories({ recap: busy(), map: MAP, closeUp: true, occasion: { kind: 'birthday', name: 'Charlie' }, age: 35 });
    storyContexts().forEach((ctx, i) => expect(wordsInBands(ctx, STORY), `story ${i + 1}`).toEqual([]));
  });

  it('never draws a photo', async () => {
    await drawRecapStories({ recap: busy(), map: MAP });
    for (const ctx of storyContexts()) expect(ctx.calls.some((c) => c.name === 'drawImage')).toBe(false);
  });

  // 19 Dec 2026, the user's wish ("update them all"): the share card's new look on every story,
  // never the old poster frame, strip or lettering
  it('draws every story in the share card’s look: cream paper, Gelasio, the site in gold at the foot', async () => {
    await drawRecapStories({ recap: busy(), map: MAP });
    storyContexts().forEach((ctx, i) => {
      const label = `story ${i + 1}`;
      expect(ctx.calls[0], label).toMatchObject({ name: 'fillRect', fillStyle: A.paper, args: [0, 0, 1080, 1920] });
      const fills = ctx.calls.filter((c) => c.name === 'fillRect').map((c) => c.fillStyle);
      expect(fills, label).not.toContain(C.frame);
      expect(fills, label).not.toContain(C.strip);
      const fonts = ctx.calls.filter((c) => c.name === 'fillText').map((c) => c.font);
      expect(fonts.every((f) => f.endsWith('Gelasio')), label).toBe(true);
      const site = ctx.calls.findLast((c) => c.name === 'fillText');
      expect(site.args[0], label).toBe('myplanetview.me');
      expect(site.fillStyle, label).toBe(A.goldInk);
      expect(site.at[1], label).toBe(STORY.siteLineY);
    });
  });
});

describe('each story', () => {
  const draw = async (kind, options = {}) => {
    await drawRecapStory(kind, { recap: year(), map: MAP, ...options });
    return contexts.at(-1);
  };

  it('the cover: the map’s name, the year big, the year’s places on the world and its numbers', async () => {
    const ctx = await draw('cover');
    const texts = textsDrawn(ctx);
    expect(texts.slice(0, 3)).toEqual(['CHARLIE & ALEX’S TRAVELS', '2025', 'My year in travel']);
    // The numbers as the share card's: big, their names in capitals under them
    expect(texts).toEqual(expect.arrayContaining(['2', 'COUNTRIES', '1', 'NEW COUNTRY', '4', 'PHOTOS']));
    expect(texts.at(-1)).toBe('myplanetview.me');
    expect(fillsOf(ctx, COUNTRY_SHAPES.FR)).toEqual(COUNTRY_SHAPES.FR.map(() => C.visits[pastelNumberFor('FR') - 1]));
    expect(new Set(fillsOf(ctx, COUNTRY_SHAPES.DE))).toEqual(new Set([A.land]));
    // The watercolour sea
    expect(ctx.calls.some((c) => c.name === 'fillRect' && c.fillStyle === A.water.base)).toBe(true);
  });

  it('the cover of a look back: the new year’s greeting, or a birthday’s age and name', async () => {
    expect(textsDrawn(await draw('cover', { occasion: { kind: 'newYear' } }))).toContain('Happy New Year! Here’s my year in travel.');
    const birthday = textsDrawn(await draw('cover', { recap: year({ year: null }), occasion: { kind: 'birthday', name: 'Charlie' }, age: 35 }));
    expect(birthday.slice(1, 3)).toEqual(['My year at 35', 'Happy birthday, Charlie!']);
    expect(textsDrawn(await draw('cover', { recap: year({ year: null }), occasion: { kind: 'birthday', name: '' }, age: 35 }))).toContain('Happy birthday!');
  });

  it('the places: how many, the continents, the new ones and every name, in the design’s colours', async () => {
    const ctx = await draw('places', { design: { countries: { FR: '#123456' } } });
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(expect.arrayContaining(['2 countries', 'On 1 continent.', 'New this year: Italy.', 'France · Italy']));
    expect(new Set(fillsOf(ctx, COUNTRY_SHAPES.FR))).toEqual(new Set(['#123456']));
    const special = textsDrawn(await draw('places', { recap: year({ specialPlaces: 1, places: ['FR', 'IT', 'AQ'] }) }));
    expect(special).toContain('On 1 continent, and 1 special place.');
  });

  it('the places close up, when chosen: one country on its own map, no world', async () => {
    const ctx = await draw('places', { recap: year({ places: ['IT'], countries: 1, newCountries: [] }), closeUp: true });
    expect(fillsOf(ctx, COUNTRY_SHAPES.FR)).toEqual([]);
    expect(fillsOf(ctx, COUNTRY_SHAPES.IT)).toEqual([]);
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['1 country', 'Italy']));
  });

  it('the photos: how many, the videos, and the countries with most, each a bar in its pastel', async () => {
    const ctx = await draw('photos', { recap: year({ videos: 2 }) });
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(expect.arrayContaining(['4 photos', 'And 2 videos.', 'MOST OF THEM IN', 'France', '3', 'Italy', '1']));
    // Each bar a rounded shape in its pastel: its width from its path's points, corners and all
    // (a short list is drawn bigger, so the corners' size isn't fixed)
    const pastels = [C.visits[pastelNumberFor('FR') - 1], C.visits[pastelNumberFor('IT') - 1]];
    const bars = ctx.calls.flatMap((c, i) => (c.name === 'fill' && pastels.includes(c.fillStyle) ? [i] : []));
    expect(bars.map((i) => ctx.calls[i].fillStyle)).toEqual(pastels);
    const widthOf = (i) => {
      const start = ctx.calls.slice(0, i).findLastIndex((c) => c.name === 'moveTo');
      const xs = ctx.calls.slice(start, i).flatMap((c) => {
        if (c.name === 'moveTo' || c.name === 'lineTo') return [c.args[0]];
        if (c.name === 'quadraticCurveTo') return [c.args[0], c.args[2]];
        return [];
      });
      return Math.max(...xs) - Math.min(...xs);
    };
    // As long as its share of the most: France's the whole width, Italy's a third
    expect(widthOf(bars[0])).toBeCloseTo(840, 5);
    expect(widthOf(bars[1])).toBeCloseTo(840 / 3, 5);
    expect(textsDrawn(await draw('photos', { recap: year({ photos: 0, videos: 1, topCountries: [] }) }))).toEqual(['CHARLIE & ALEX’S TRAVELS', '0 photos', 'And 1 video.', 'myplanetview.me']);
  });

  it('the stamps: how many, each landmark and its country, and how many more', async () => {
    expect(textsDrawn(await draw('stamps'))).toEqual(expect.arrayContaining(['2 landmarks stamped', 'New stamps in my passport', 'Colosseum', 'Italy', 'Eiffel Tower', 'France']));
    const many = textsDrawn(await draw('stamps', { recap: busy() }));
    const listed = many.filter((text) => text.startsWith('Landmark number'));
    expect(listed.length).toBeGreaterThan(4);
    expect(many).toContain(`And ${30 - listed.length} more landmarks.`);
  });

  // 19 Dec 2026, the user's report: a short list sat under the title over a half-empty story.
  // What a story shows is in the middle of the room between the title's rule and the address
  it('puts a short list in the middle of the room, as much room above it as below', async () => {
    const ctx = await draw('stamps');
    const first = ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'Colosseum');
    const last = ctx.calls.find((c) => c.name === 'fillText' && c.args[0] === 'France');
    const roomTop = STORY.ruleY + 120;
    const above = first.at[1] - 36 - roomTop;
    const below = STORY.contentBottom - (last.at[1] + 8);
    expect(above).toBeGreaterThan(300);
    expect(Math.abs(above - below)).toBeLessThan(40);
  });

  it('the trips and moments: each trip with its days, then the moments', async () => {
    const texts = textsDrawn(await draw('trips'));
    expect(texts).toEqual(
      expect.arrayContaining(['1 trip and 1 moment', 'Italian summer', tripDatesOf(year().trips[0]), 'And 1 moment on my map’s timeline.']),
    );
    const many = textsDrawn(await draw('trips', { recap: busy() }));
    const listed = many.filter((text) => text.startsWith('Trip number'));
    expect(many[1]).toBe('14 trips and 40 moments');
    expect(many).toContain(`And ${14 - listed.length} more trips.`);
    expect(textsDrawn(await draw('trips', { recap: year({ moments: 0 }) }))).not.toContain('And 0 moments on my map’s timeline.');
  });

  it('the year’s card: the share card as a story', async () => {
    const ctx = await draw('share');
    expect([ctx.canvas.width, ctx.canvas.height]).toEqual([1080, 1920]);
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['CHARLIE & ALEX’S TRAVELS', '2025 in travel', 'France · Italy', 'myplanetview.me']));
  });
});
