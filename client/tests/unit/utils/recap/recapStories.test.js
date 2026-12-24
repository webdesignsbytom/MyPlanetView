import { beforeEach, describe, expect, it, vi } from 'vitest';
import { STORY_NAMES, drawRecapStories, drawRecapStory, storyFileName, yearCardStoryDesign } from '@/utils/recap/recapStories';
import { recapCardOptions, recapSlides } from '@/utils/recap/recap';
import { cardLayout } from '@/utils/shareCard/drawShareCard';
import { CARD_DESIGN_KEY, keepCardDesign } from '@/utils/shareCard/cardDesignChoice';
import { FakePath2D, fakeContext, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

// "Your year in travel" as stories (10 Dec 2026, job 7): one 9:16 picture a slide, its words
// clear of a story's top and bottom bands; since 24 Dec 2026 each on the share cards' ticket
// (utils/pictures/ticketPictures.js), Navy, Cream or Admit one

let contexts;
// The pictures this pretend browser loads (jsdom loads none): their addresses
let picturesLoaded;
class FakeImage {
  constructor() {
    this.width = 1200;
    this.height = 800;
    this.naturalWidth = 1200;
    this.naturalHeight = 800;
  }
  set src(url) {
    this.url = url;
    picturesLoaded.push(url);
    setTimeout(() => this.onload?.(), 0);
  }
  get src() {
    return this.url;
  }
}

beforeEach(() => {
  contexts = [];
  picturesLoaded = [];
  window.localStorage.removeItem(CARD_DESIGN_KEY);
  vi.stubGlobal('Path2D', FakePath2D);
  vi.stubGlobal('Image', FakeImage);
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
const photo = (i, countryCode) => ({ id: `p${i}`, countryCode, displayUrl: `/photos/${i}.webp`, thumbUrl: `/photos/${i}-t.webp` });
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
  highlights: [photo(1, 'FR'), photo(2, 'IT')],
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
    highlights: [photo(1, 'FR'), photo(2, 'ZA'), photo(3, 'NZ'), photo(4, 'IT')],
    moments: 40,
    trips: Array.from({ length: 14 }, (_, i) => trip(i)),
    stamps: { count: 30, landmarks: Array.from({ length: 12 }, (_, i) => landmark(i)) },
  });
const storyContexts = () => contexts.filter((ctx) => ctx.canvas.height === STORY.height);
// The words in a story's bands but the site's address, which sits where the share cards' stories
// have it, at the bottom band's edge
const inBands = (ctx) => wordsInBands(ctx, STORY).filter((line) => !line.startsWith('MYPLANETVIEW.ME'));
// The story drawn last, and every word drawn for it (a stamp's words are drawn on its own sheet,
// a letter at a time round its rings)
const draw = async (kind, options = {}) => {
  await drawRecapStory(kind, { recap: year(), map: MAP, ...options });
  return storyContexts().at(-1);
};
const lettersOnSheets = () =>
  contexts
    .filter((ctx) => ctx.canvas.height !== STORY.height)
    .map((ctx) => textsDrawn(ctx).join(''))
    .join(' ');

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

  it('keeps every word of every story out of the bands, on a busy year, on every ticket', async () => {
    for (const look of ['navy', 'cream', 'window']) {
      contexts = [];
      await drawRecapStories({ recap: busy(), map: { ...MAP, name: 'The longest name anybody ever gave a travel map of the world' }, look });
      const drawn = storyContexts();
      expect(drawn).toHaveLength(6);
      drawn.forEach((ctx, i) => expect(inBands(ctx), `${look} story ${i + 1}`).toEqual([]));
    }
  });

  it('keeps a close-up’s and a birthday’s words out of the bands too', async () => {
    await drawRecapStories({ recap: busy(), map: MAP, closeUp: true, occasion: { kind: 'birthday', name: 'Charlie' }, age: 35 });
    storyContexts().forEach((ctx, i) => expect(inBands(ctx), `story ${i + 1}`).toEqual([]));
  });

  // 24 Dec 2026, the user's decision: the photos' story shows the year's photos
  it('draws photos on the photos’ story only: three of the year’s best', async () => {
    // Photos of their own, not loaded by the stories before
    const highlights = [photo(31, 'FR'), photo(32, 'ZA'), photo(33, 'NZ'), photo(34, 'IT')];
    const stories = await drawRecapStories({ recap: { ...busy(), highlights }, map: MAP });
    expect(picturesLoaded).toEqual(['/photos/31.webp', '/photos/32.webp', '/photos/33.webp']);
    const drawnPhotos = storyContexts().map((ctx) => ctx.calls.filter((c) => c.name === 'drawImage' && c.args[0] instanceof FakeImage).length);
    expect(drawnPhotos[stories.findIndex((story) => story.kind === 'photos')]).toBe(3);
    expect(drawnPhotos.filter(Boolean)).toHaveLength(1);
  });
});

describe('each story', () => {
  it('the cover: the map’s name, the year big, the greeting and the year’s places named', async () => {
    const words = textsDrawn(await draw('cover'));
    expect(words).toEqual(expect.arrayContaining(['CHARLIE & ALEX’S TRAVELS', '2025', 'My year in travel', 'France  ·  Italy']));
  });

  it('the cover of a look back: the new year’s greeting, or a birthday’s age and name', async () => {
    expect(textsDrawn(await draw('cover', { occasion: { kind: 'newYear' } }))).toContain('Happy New Year! Here’s my year in travel.');
    const birthday = textsDrawn(await draw('cover', { occasion: { kind: 'birthday', name: 'Charlie' }, age: 35 }));
    expect(birthday).toEqual(expect.arrayContaining(['My year at 35', 'Happy birthday, Charlie!']));
  });

  it('the places: how many, the new ones and each country', async () => {
    const words = textsDrawn(await draw('places'));
    expect(words).toEqual(expect.arrayContaining(['2 countries', '1 of them new']));
  });

  it('the stamps: how many, each landmark round the top of its stamp, its country round the foot, the year on its band', async () => {
    const words = textsDrawn(await draw('stamps'));
    expect(words).toEqual(expect.arrayContaining(['2 stamps', 'in 2 countries']));
    const letters = lettersOnSheets();
    for (const name of ['COLOSSEUM', 'EIFFEL TOWER', 'ITALY', 'FRANCE']) expect(letters).toContain(name);
    expect(letters).toContain('2025');
  });

  it('the trips and moments: how many of each', async () => {
    const words = textsDrawn(await draw('trips'));
    expect(words).toEqual(expect.arrayContaining(['1 trip', 'and 1 moment']));
  });

  it('draws on the ticket chosen: Admit one says so', async () => {
    expect(textsDrawn(await draw('cover', { look: 'window' }))).toContain('ADMIT ONE');
    expect(textsDrawn(await draw('cover', { look: 'navy' }))).not.toContain('ADMIT ONE');
  });

  it('the year’s card: the share card as a story, on the stories’ ticket', async () => {
    const ctx = await draw('share', { look: 'cream' });
    expect([ctx.canvas.width, ctx.canvas.height]).toEqual([1080, 1920]);
    expect(textsDrawn(ctx)).toContain('myplanetview.me'.toUpperCase());
  });
});

describe('the year’s card as a story', () => {
  const card = () => recapCardOptions(year(), MAP);

  it('takes the layout chosen for the card on the share slide, on the stories’ ticket', () => {
    keepCardDesign('year', { design: 'yearMonthsCream', mapStyle: 'blue-classic' });
    expect(yearCardStoryDesign(card(), 'window')).toEqual({ design: 'yearMonthsWindow', mapStyle: 'blue-classic' });
    expect(yearCardStoryDesign(card(), 'navy')).toEqual({ design: 'yearMonths', mapStyle: 'blue-classic' });
    // Shapes and months is its own layout, not Shapes'
    keepCardDesign('year', { design: 'yearShapesMonths' });
    expect(yearCardStoryDesign(card(), 'cream').design).toBe('yearShapesMonthsCream');
  });

  it('starts from the first layout when none was chosen', () => {
    expect(yearCardStoryDesign(card(), 'cream')).toEqual({ design: 'yearStackCream', mapStyle: null });
  });
});
