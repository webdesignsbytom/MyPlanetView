// Searching a map's photos (src/utils/photoSearch.js; docs/API.md "Photo tags and search").
import { describe, expect, it } from 'vitest';
import {
  PHOTO_SEARCH_MAX,
  PHOTO_SEARCH_PER_KIND,
  TAG_PHOTOS_MAX,
  cleanSearchText,
  mapTagCounts,
  matchesSearch,
  parsePhotoSearchFilters,
  parseTagPhotos,
  parseTagRename,
  photoSearchResults,
  searchKey,
} from '../src/utils/photoSearch.js';

const ID = (n) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;

describe('cleanSearchText', () => {
  it('keeps one line of single spaces, cut to the most', () => {
    expect(cleanSearchText('  sunset \n over\tthe   sea ')).toBe('sunset over the sea');
    expect(cleanSearchText('<b>beach</b>')).toBe('beach');
    expect(cleanSearchText('x'.repeat(100))).toHaveLength(PHOTO_SEARCH_MAX);
    expect(cleanSearchText('   ')).toBe('');
    expect(cleanSearchText(7)).toBe('');
  });
});

describe('matchesSearch', () => {
  it('finds every word anywhere, whatever its capitals and accents', () => {
    expect(searchKey('Família')).toBe('familia');
    expect(matchesSearch('Sagrada Família', 'familia')).toBe(true);
    expect(matchesSearch('Sagrada Família', 'sagrada fam')).toBe(true);
    expect(matchesSearch('Sagrada Família', 'fam rome')).toBe(false);
    expect(matchesSearch('Anything', '')).toBe(false);
  });
});

describe('parsePhotoSearchFilters', () => {
  it('takes a tag, words, a moment kind and a One Shot, each cleaned or checked', () => {
    expect(parsePhotoSearchFilters({})).toEqual({ ok: true, value: {} });
    expect(parsePhotoSearchFilters({ tag: '#Sunset ', q: ' old  town ', momentKind: 'SAFARI', oneShot: 'lion' })).toEqual({
      ok: true,
      value: { tag: 'Sunset', q: 'old town', momentKind: 'SAFARI', oneShot: 'lion' },
    });
  });

  it('refuses one that can’t be', () => {
    expect(parsePhotoSearchFilters({ tag: '  ' }).ok).toBe(false);
    expect(parsePhotoSearchFilters({ q: '' }).ok).toBe(false);
    expect(parsePhotoSearchFilters({ momentKind: 'PARTY' }).ok).toBe(false);
    expect(parsePhotoSearchFilters({ oneShot: 'unicorn' }).ok).toBe(false);
  });
});

describe('mapTagCounts', () => {
  it('makes one tag of every spelling, written as most of its photos have it, most photos first', () => {
    expect(
      mapTagCounts([
        { tag: 'sunset', count: 3 },
        { tag: 'Sunset', count: 1 },
        { tag: 'Beach', count: 2 },
        { tag: 'beach', count: 2 },
        { tag: 'Food', count: 4 },
      ]),
    ).toEqual([
      // Two spellings on as many photos: the first A to Z, lower case before capitals
      { tag: 'beach', count: 4 },
      { tag: 'Food', count: 4 },
      { tag: 'sunset', count: 4 },
    ]);
    expect(mapTagCounts([{ tag: 'a', count: 1 }, { tag: 'b', count: 5 }])).toEqual([
      { tag: 'b', count: 5 },
      { tag: 'a', count: 1 },
    ]);
    expect(mapTagCounts([])).toEqual([]);
  });
});

describe('parseTagPhotos and parseTagRename', () => {
  it('takes a tag and 1 to the most photo ids, repeats dropped', () => {
    expect(parseTagPhotos({ tag: ' #beach ', photoIds: [ID(1), ID(2), ID(1)] })).toEqual({ ok: true, value: { tag: 'beach', photoIds: [ID(1), ID(2)] } });
    expect(parseTagPhotos({ tag: 'beach', photoIds: [] }).ok).toBe(false);
    expect(parseTagPhotos({ tag: '', photoIds: [ID(1)] }).ok).toBe(false);
    expect(parseTagPhotos({ tag: 'beach', photoIds: ['nope'] }).ok).toBe(false);
    expect(parseTagPhotos({ tag: 'beach', photoIds: Array.from({ length: TAG_PHOTOS_MAX + 1 }, (_, i) => ID(i)) }).ok).toBe(false);
    expect(parseTagPhotos(undefined).ok).toBe(false);
  });

  it('renames from one cleaned name to another', () => {
    expect(parseTagRename({ from: 'beach', to: ' #Beaches ' })).toEqual({ ok: true, value: { from: 'beach', to: 'Beaches' } });
    expect(parseTagRename({ from: 'beach' }).ok).toBe(false);
    expect(parseTagRename({ from: '', to: 'x' }).ok).toBe(false);
  });
});

describe('photoSearchResults', () => {
  const facts = {
    tags: [
      { tag: 'sunset', count: 4 },
      { tag: 'Sun hats', count: 1 },
      { tag: 'beach', count: 9 },
    ],
    countries: [
      { code: 'SD', name: 'Sudan', count: 2 },
      { code: 'FR', name: 'France', count: 12 },
    ],
    landmarks: [{ id: ID(1), name: 'Sun Temple, Konârak', count: 3 }],
    trips: [{ id: ID(2), title: 'Summer sun', count: 0 }],
    years: [
      { year: 2019, count: 5 },
      { year: 2020, count: 2 },
      { year: 1999, count: 1 },
    ],
    moments: [{ kind: 'BEACH', label: 'Beach day', count: 2 }],
    oneShots: [{ key: 'midnight-sun', name: 'The midnight sun', count: 1 }],
    captions: 6,
  };

  it('lists what holds the words, by kind, most photos first, with what to filter by', () => {
    expect(photoSearchResults('sun', facts)).toEqual([
      { kind: 'tag', value: 'sunset', label: 'sunset', count: 4 },
      { kind: 'tag', value: 'Sun hats', label: 'Sun hats', count: 1 },
      { kind: 'landmark', value: ID(1), label: 'Sun Temple, Konârak', count: 3 },
      { kind: 'oneShot', value: 'midnight-sun', label: 'The midnight sun', count: 1 },
      { kind: 'caption', value: 'sun', label: 'sun', count: 6 },
    ]);
  });

  it('finds a year by its digits, newest first, and a moment by its words', () => {
    expect(photoSearchResults('20', { years: facts.years })).toEqual([
      { kind: 'year', value: '2020', label: '2020', count: 2 },
      { kind: 'year', value: '2019', label: '2019', count: 5 },
    ]);
    expect(photoSearchResults('beach', facts).map((r) => r.kind)).toEqual(['tag', 'moment', 'caption']);
  });

  it('lists no more than the most of each kind, and nothing for no words', () => {
    const many = Array.from({ length: 20 }, (_, i) => ({ tag: `tag ${i}`, count: i + 1 }));
    expect(photoSearchResults('tag', { tags: many })).toHaveLength(PHOTO_SEARCH_PER_KIND);
    expect(photoSearchResults('tag', { tags: many })[0]).toEqual({ kind: 'tag', value: 'tag 19', label: 'tag 19', count: 20 });
    expect(photoSearchResults('  ', facts)).toEqual([]);
  });
});
