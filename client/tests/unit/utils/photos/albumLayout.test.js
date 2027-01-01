// The photo album's galleries (src/utils/photos/albumLayout.js; 17 Dec 2026, the user's redesign):
// their sorts, tiles or a list, the newest added's headings and a photo's words.
import { beforeEach, describe, expect, it } from 'vitest';
import {
  ALBUM_LAYOUT_KEY,
  ALBUM_SORT_KEY,
  CARD_SORTS_FOR,
  addedHeading,
  addedMonthHeading,
  chosenWords,
  firstSort,
  keepAlbumLayout,
  keepAlbumSort,
  keptAlbumLayout,
  keptAlbumSort,
  photoLine,
  photoName,
  photoPlace,
  sortChoices,
  sortFilters,
  sortFolders,
  usableSort,
} from '@/utils/photos/albumLayout';

beforeEach(() => sessionStorage.clear());

describe('the sorts', () => {
  it('offers each gallery its own sorts, its own first', () => {
    expect(sortChoices('added').map((s) => s.label)).toEqual(['Newest added first', 'Oldest added first']);
    expect(sortChoices('taken').map((s) => s.label)).toEqual(['Newest taken first', 'Oldest taken first']);
    // A country's or a trip's has its own order ("your own order", the user's answer)
    expect(sortChoices('gallery').map((s) => s.label)).toEqual(['Your order', 'Newest taken first', 'Oldest taken first']);
    expect(firstSort('gallery')).toBe('gallery');
    expect(usableSort('added', 'takenOldest')).toBe('addedNewest');
    expect(usableSort('taken', 'takenOldest')).toBe('takenOldest');
  });

  it('asks the photo list for each sort’s order, nothing for its own', () => {
    expect(sortFilters('addedNewest')).toEqual({});
    expect(sortFilters('addedOldest')).toEqual({ order: 'firstAdded' });
    expect(sortFilters('takenNewest')).toEqual({ order: 'recent' });
    expect(sortFilters('takenOldest')).toEqual({ order: 'taken' });
    expect(sortFilters('gallery')).toEqual({});
  });

  it('keeps each kind of gallery’s sort and the layout for the visit, only ones it offers', () => {
    expect(keptAlbumSort('taken')).toBe('takenNewest');
    keepAlbumSort('taken', 'takenOldest');
    keepAlbumSort('countryCards', 'most');
    expect(keptAlbumSort('taken')).toBe('takenOldest');
    expect(keptAlbumSort('countryCards', CARD_SORTS_FOR.country)).toBe('most');
    expect(JSON.parse(sessionStorage.getItem(ALBUM_SORT_KEY))).toEqual({ taken: 'takenOldest', countryCards: 'most' });
    sessionStorage.setItem(ALBUM_SORT_KEY, JSON.stringify({ added: 'nonsense' }));
    expect(keptAlbumSort('added')).toBe('addedNewest');
    sessionStorage.setItem(ALBUM_SORT_KEY, '{broken');
    expect(keptAlbumSort('added')).toBe('addedNewest');

    expect(keptAlbumLayout()).toBe('grid');
    keepAlbumLayout('list');
    expect(keptAlbumLayout()).toBe('list');
    sessionStorage.setItem(ALBUM_LAYOUT_KEY, 'table');
    expect(keptAlbumLayout()).toBe('grid');
  });

  it('sorts the cards, the photos on no country or trip always last', () => {
    const folders = [
      { key: 'unplaced', kind: 'unplaced', title: 'No country yet', count: 20 },
      { key: 'FR', kind: 'country', title: 'France', count: 3, lastShotAt: '2019-06-01' },
      { key: 'VN', kind: 'country', title: 'Vietnam', count: 11, lastShotAt: '2020-01-05' },
      { key: 'AT', kind: 'country', title: 'Austria', count: 3, lastShotAt: '2026-02-01' },
    ];
    const keys = (id) => sortFolders(folders, id).map((f) => f.key);
    expect(keys('name')).toEqual(['AT', 'FR', 'VN', 'unplaced']);
    expect(keys('most')).toEqual(['VN', 'AT', 'FR', 'unplaced']);
    expect(keys('newest')).toEqual(['AT', 'VN', 'FR', 'unplaced']);
    const trips = [
      { key: 'none', kind: 'trip', tripId: 'none', title: 'Not on a trip', count: 4 },
      { key: 'a', kind: 'trip', tripId: 'a', title: 'Spring', trip: { startDate: '2019-04-10' }, count: 2 },
      { key: 'b', kind: 'trip', tripId: 'b', title: 'Summer', trip: { startDate: '2025-07-02' }, count: 3 },
      { key: 'c', kind: 'trip', tripId: 'c', title: 'Someday', trip: { startDate: null }, count: 1 },
    ];
    expect(sortFolders(trips, 'newest').map((f) => f.key)).toEqual(['b', 'a', 'c', 'none']);
    expect(sortFolders(trips, 'oldest').map((f) => f.key)).toEqual(['a', 'b', 'c', 'none']);
  });
});

describe('the newest added’s headings', () => {
  // 17 Dec 2026, 15:00 on this device's calendar
  const now = new Date(2026, 11, 17, 15, 0).getTime();
  const addedOn = (y, m, d, h = 12) => ({ addedAt: new Date(y, m, d, h).toISOString() });

  it('says Today, Yesterday, the last 7 and 30 days, then the month', () => {
    expect(addedHeading(addedOn(2026, 11, 17, 0), now)).toBe('Today');
    expect(addedHeading(addedOn(2026, 11, 16, 23), now)).toBe('Yesterday');
    expect(addedHeading(addedOn(2026, 11, 11), now)).toBe('Last 7 days');
    expect(addedHeading(addedOn(2026, 11, 10), now)).toBe('Last 30 days');
    expect(addedHeading(addedOn(2026, 10, 18), now)).toBe('Last 30 days');
    expect(addedHeading(addedOn(2026, 10, 17), now)).toBe('November 2026');
    expect(addedHeading({ addedAt: null }, now)).toBe('Added earlier');
  });

  it('heads the oldest added first by the month added', () => {
    expect(addedMonthHeading(addedOn(2019, 3, 2))).toBe('April 2019');
    expect(addedMonthHeading({})).toBe('Added earlier');
  });
});

describe('a photo’s words', () => {
  const petra = { countryCode: 'JO', landmarks: [{ name: 'Petra', confirmed: true }], takenAt: '2023-07-04' };

  it('says where: the landmark and country, else the country, else that it has none', () => {
    expect(photoPlace(petra)).toBe('Petra, Jordan');
    // A suggestion isn't said
    expect(photoPlace({ countryCode: 'JO', landmarks: [{ name: 'Petra', confirmed: false }] })).toBe('Jordan');
    // One of the unplaced photos (2 Jan 2027, the browser test run's finding 16: one name for them)
    expect(photoPlace({ countryCode: null })).toBe('Unplaced');
    // In a country's own gallery, only the landmark
    expect(photoPlace(petra, { country: false })).toBe('Petra');
    expect(photoPlace({ countryCode: 'JO' }, { country: false })).toBeNull();
  });

  it('names a photo in the list, with where and when under it', () => {
    expect(photoName({ ...petra, caption: ' The Treasury ' })).toBe('The Treasury');
    expect(photoName(petra)).toBe('Petra, Jordan');
    expect(photoName({ kind: 'VIDEO' }, null)).toBe('Video');
    expect(photoLine({ ...petra, caption: 'The Treasury' })).toBe('Petra, Jordan · Taken 4 Jul 2023');
    expect(photoLine(petra)).toBe('Taken 4 Jul 2023');
    expect(photoLine({ countryCode: 'FR', addedAt: '2026-12-01T09:00:00Z' })).toBe('Added 1 Dec 2026');
    expect(chosenWords(3)).toBe('3 chosen');
  });
});
