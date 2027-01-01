import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('@/api/travelApi', () => ({ getYearRecap: vi.fn(), getRangeRecap: vi.fn() }));

import { getRangeRecap, getYearRecap } from '@/api/travelApi';

let recap;
beforeEach(async () => {
  // The session's recaps are kept in the module: each test starts afresh
  vi.resetModules();
  getYearRecap.mockReset();
  getRangeRecap.mockReset();
  recap = await import('@/utils/recap/recap');
});

const year = (extra = {}) => ({
  year: 2025,
  places: ['FR', 'IT'],
  countries: 2,
  newCountries: ['IT'],
  photos: 4,
  videos: 0,
  stamps: { count: 4 },
  trips: [{ id: 't1' }],
  moments: 1,
  ...extra,
});
const empty = () => year({ places: [], countries: 0, newCountries: [], photos: 0, videos: 0, stamps: { count: 0 }, trips: [], moments: 0 });

// 22 Dec 2026, the user's pick: the map's tag with a passport stamp and the year's stamps and photos
describe('the tag’s stamp and words', () => {
  const landmarks = [{ id: 'l1', name: 'Eiffel Tower', countryCode: 'FR' }];
  it('stamps the first new country, with the year for its date, and counts its new stamps and photos', () => {
    expect(recap.recapTagParts(year({ stamps: { count: 4, landmarks } }), 2025)).toEqual({ stamp: { code: 'IT', foot: '2025' }, words: '5 new stamps, 4 photos' });
  });

  it('with no new country, a stamped landmark’s country, then the most photographed one', () => {
    expect(recap.recapTagParts(year({ newCountries: [], stamps: { count: 1, landmarks } }), 2025)).toEqual({ stamp: { code: 'FR', foot: '2025' }, words: '1 new stamp, 4 photos' });
    const photosOnly = year({ newCountries: [], stamps: { count: 0, landmarks: [] }, topCountries: [{ countryCode: 'ES', photos: 1 }], photos: 1 });
    expect(recap.recapTagParts(photosOnly, 2025)).toEqual({ stamp: { code: 'ES', foot: '2025' }, words: '1 photo' });
  });

  it('with none of them, no stamp and no words', () => {
    expect(recap.recapTagParts(empty(), 2025)).toEqual({ stamp: null, words: '' });
    expect(recap.recapTagParts(null, 2025)).toEqual({ stamp: null, words: '' });
  });
});

describe('which year, and when', () => {
  it('shows last year in January, this year otherwise', () => {
    expect(recap.recapYearFor(new Date(2027, 0, 31))).toBe(2026);
    expect(recap.recapYearFor(new Date(2026, 1, 1))).toBe(2026);
    expect(recap.recapYearFor(new Date(2026, 11, 31))).toBe(2026);
  });

  it('offers the recap in December and January only', () => {
    expect(recap.isRecapSeason(new Date(2026, 11, 1))).toBe(true);
    expect(recap.isRecapSeason(new Date(2027, 0, 15))).toBe(true);
    expect(recap.isRecapSeason(new Date(2026, 10, 30))).toBe(false);
    expect(recap.isRecapSeason(new Date(2026, 1, 1))).toBe(false);
  });
});

describe('recapHasAnything and recapSlides', () => {
  it('knows a year with nothing in it', () => {
    expect(recap.recapHasAnything(empty())).toBe(false);
    expect(recap.recapHasAnything(null)).toBe(false);
    expect(recap.recapHasAnything({ ...empty(), videos: 1 })).toBe(true);
    expect(recap.recapHasAnything({ ...empty(), moments: 2 })).toBe(true);
    expect(recap.recapSlides(empty())).toEqual([]);
  });

  it('gives only the slides with something to show, the share card last', () => {
    // The year in numbers before the card when it has two or more (22 Dec 2026, the user's wish)
    expect(recap.recapSlides(year())).toEqual(['cover', 'places', 'photos', 'stamps', 'trips', 'stats', 'share']);
    expect(recap.recapSlides({ ...empty(), videos: 2 })).toEqual(['cover', 'photos', 'share']);
    expect(recap.recapSlides({ ...empty(), moments: 1, stamps: undefined })).toEqual(['cover', 'trips', 'share']);
  });

  // docs/adverts/PLACEMENTS.md (29 Dec 2026, the user: "i agree with 3")
  it('puts our advert just before the share card where the map shows them', () => {
    expect(recap.recapSlides(year(), { advert: true })).toEqual(['cover', 'places', 'photos', 'stamps', 'trips', 'stats', 'advert', 'share']);
    expect(recap.recapSlides({ ...empty(), videos: 2 }, { advert: true })).toEqual(['cover', 'photos', 'advert', 'share']);
    expect(recap.recapSlides(empty(), { advert: true })).toEqual([]);
  });
});

// 2 Jan 2027, the browser test run's finding 28: the contents went 2, 3, 4, 6, the advert taking 5
describe('recapSlideNumber and recapSlideCount', () => {
  const numbers = (slides) => slides.map((_, index) => recap.recapSlideNumber(slides, index));

  it('numbers the year’s own slides from 1 with no gap, our advert unnumbered and uncounted', () => {
    const withAdvert = recap.recapSlides(year(), { advert: true });
    expect(numbers(withAdvert)).toEqual([1, 2, 3, 4, 5, 6, null, 7]);
    expect(recap.recapSlideCount(withAdvert)).toBe(7);
    // A short year: the cover, the photos, the advert and the share card
    const short = recap.recapSlides({ ...empty(), videos: 2 }, { advert: true });
    expect(numbers(short)).toEqual([1, 2, null, 3]);
    expect(recap.recapSlideCount(short)).toBe(3);
  });

  it('numbers them the same without the advert (someone paying)', () => {
    const slides = recap.recapSlides(year());
    expect(numbers(slides)).toEqual([1, 2, 3, 4, 5, 6, 7]);
    expect(recap.recapSlideCount(slides)).toBe(7);
  });

  it('gives no number past the end, and none to count with no slides', () => {
    expect(recap.recapSlideNumber(['cover', 'share'], 2)).toBe(null);
    expect(recap.recapSlideCount([])).toBe(0);
  });
});

describe('recapCardOptions', () => {
  it('makes the year’s card with three numbers, in the shown design’s colours', () => {
    expect(recap.recapCardOptions(year(), { name: 'Our map', splitUk: true }, { countries: { FR: '#112233' } })).toEqual({
      kind: 'year',
      ticket: {
        title: '2025',
        tagline: 'My year in travel',
        trips: [{ title: undefined, month: null, dates: '', places: [] }],
        countries: [
          { code: 'FR', name: 'France', month: null, isNew: false },
          { code: 'IT', name: 'Italy', month: null, isNew: true },
        ],
      },
      kicker: 'Our map',
      title: '2025 in travel',
      highlight: ['FR', 'IT'],
      stats: [
        { value: 2, label: 'countries' },
        { value: 1, label: 'new country' },
        { value: 4, label: 'photos' },
      ],
      splitUk: true,
      colours: { FR: '#112233' },
      mapView: 'world',
      fileName: 'my-planet-view-2025.png',
      shareText: 'My 2025 in travel: 2 countries.',
    });
  });

  // 2 Jan 2027, the browser test run's finding 38: a visitor's card is of the owner's year
  it('names the owner on a visitor’s year card, or the map with no name', () => {
    const riley = recap.recapCardOptions(year(), { name: 'M' }, null, { whose: 'Riley' });
    expect(riley.ticket.tagline).toBe('Riley’s year in travel');
    expect(riley.shareText).toBe('Riley’s 2025 in travel: 2 countries.');
    const unnamed = recap.recapCardOptions(year(), { name: 'M' }, null, { whose: '' });
    expect(unnamed.ticket.tagline).toBe('This map’s year in travel');
    expect(unnamed.shareText).toBe('This map’s 2025 in travel: 2 countries.');
    expect(recap.recapCardOptions(year(), { name: 'M' }, null, { whose: null }).ticket.tagline).toBe('My year in travel');
  });

  // 22 Dec 2026: the year cover's designs (ticketCards.js) list its trips and its countries, each
  // with the month (0 is January) it started or was first reached that year (the recap's `firstReached`)
  it('gives the year cover its trips and countries, each with its month', () => {
    const data = year({
      places: ['FR', 'IT', 'AQ'],
      trips: [
        { id: 't1', title: 'Italian summer', startDate: '2025-07-01', endDate: '2025-07-14', countryCodes: ['IT', 'FR'] },
        { id: 't2', title: 'Undated', startDate: null, endDate: null, countryCodes: ['FR'] },
      ],
      firstReached: [
        { countryCode: 'FR', on: '2025-03-02' },
        { countryCode: 'IT', on: '2025-07-01' },
      ],
    });
    const { ticket } = recap.recapCardOptions(data, { name: 'M' });
    expect(ticket.trips).toEqual([
      { title: 'Italian summer', month: 6, dates: '1 – 14 July 2025', places: ['Italy', 'France'] },
      { title: 'Undated', month: 2, dates: '', places: ['France'] },
    ]);
    // Antarctica isn't a country on the cover's list
    expect(ticket.countries).toEqual([
      { code: 'FR', name: 'France', month: 2, isNew: false },
      { code: 'IT', name: 'Italy', month: 6, isNew: true },
    ]);
    expect(recap.recapCardOptions(year({ year: null }), { name: 'M' }, null, { age: 35 }).ticket).toMatchObject({ title: 'My year at 35', tagline: '' });
  });

  // 24 Nov 2026, the user's wish: "offer both on the year card"
  it('shows the whole world, or the places close up when asked', () => {
    expect(recap.recapCardOptions(year(), { name: 'M' }).mapView).toBe('world');
    expect(recap.recapCardOptions(year(), { name: 'M' }, null, { closeUp: true }).mapView).toBe('fit');
  });

  it('fills the numbers with stamps, then trips, when there are fewer', () => {
    const options = recap.recapCardOptions(year({ countries: 1, newCountries: [], photos: 0, stamps: { count: 1 }, trips: [{}, {}] }), { name: 'M' });
    expect(options.stats).toEqual([
      { value: 1, label: 'country' },
      { value: 1, label: 'landmark' },
      { value: 2, label: 'trips' },
    ]);
    expect(options).toMatchObject({ colours: null, splitUk: false, shareText: 'My 2025 in travel: 1 country.' });
  });

  // The year since a birthday (8 Dec 2026): the year at an age
  it('makes the year since a birthday the year at that age', () => {
    expect(recap.recapCardOptions(year({ year: null }), { name: 'M' }, null, { age: 35 })).toMatchObject({
      title: 'My year at 35',
      fileName: 'my-planet-view-at-35.png',
      shareText: 'My year of travel at 35: 2 countries.',
    });
  });
});

describe('loadYearRecap', () => {
  it('asks once per map and year in a session', async () => {
    getYearRecap.mockResolvedValue({ recap: year() });
    const first = await recap.loadYearRecap('m1', 2025);
    const again = await recap.loadYearRecap('m1', 2025);
    expect(first).toEqual(year());
    expect(again).toBe(first);
    expect(getYearRecap).toHaveBeenCalledTimes(1);
    await recap.loadYearRecap('m1', 2024);
    await recap.loadYearRecap('m2', 2025);
    expect(getYearRecap).toHaveBeenCalledTimes(3);
  });

  it('asks again after a failure', async () => {
    getYearRecap.mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce({ recap: year() });
    await expect(recap.loadYearRecap('m1', 2025)).rejects.toThrow('offline');
    await expect(recap.loadYearRecap('m1', 2025)).resolves.toEqual(year());
    expect(getYearRecap).toHaveBeenCalledTimes(2);
  });
});

describe('loadRangeRecap', () => {
  it('asks once per map and pair of days in a session, apart from the years', async () => {
    const since = year({ year: null, from: '2025-01-14', to: '2026-01-14' });
    getRangeRecap.mockResolvedValue({ recap: since });
    expect(await recap.loadRangeRecap('m1', '2025-01-14', '2026-01-14')).toEqual(since);
    await recap.loadRangeRecap('m1', '2025-01-14', '2026-01-14');
    expect(getRangeRecap).toHaveBeenCalledTimes(1);
    expect(getRangeRecap).toHaveBeenCalledWith('m1', { from: '2025-01-14', to: '2026-01-14' });
    await recap.loadRangeRecap('m1', '2024-01-14', '2025-01-14');
    expect(getRangeRecap).toHaveBeenCalledTimes(2);
    expect(getYearRecap).not.toHaveBeenCalled();
  });
});
