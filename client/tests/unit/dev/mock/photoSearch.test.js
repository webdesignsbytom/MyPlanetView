// Mock mode's photo tags and search (src/dev/mock/photoSearch.js; docs/API.md "Photo tags and
// search"): the server's rules (server/src/utils/photoSearch.js), compared here, and the client's
// copies of its numbers (src/utils/photos/photoSearch.js).
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/photoSearch.js';
import * as serverTags from '../../../../../server/src/utils/photoTags.js';
import * as mock from '@/dev/mock/photoSearch';
import * as client from '@/utils/photos/photoSearch';

const UUID = '7d1f8c55-6a0e-4b39-9f3c-2b8f4a1e6c10';
const OTHER = 'c3a1e2b4-1d2c-4e5f-8a9b-0c1d2e3f4a5b';

describe('the numbers', () => {
  it('are the server’s, in the mock and the client', () => {
    for (const copy of [mock, client]) {
      expect(copy.PHOTO_SEARCH_KINDS).toEqual(server.PHOTO_SEARCH_KINDS);
      expect(copy.PHOTO_SEARCH_MAX).toBe(server.PHOTO_SEARCH_MAX);
      expect(copy.TAG_PHOTOS_MAX).toBe(server.TAG_PHOTOS_MAX);
    }
    expect(mock.PHOTO_SEARCH_PER_KIND).toBe(server.PHOTO_SEARCH_PER_KIND);
    expect(client.PHOTO_TAG_MAX).toBe(serverTags.PHOTO_TAG_MAX);
    expect(Object.keys(client.SEARCH_KIND_HEADINGS)).toEqual(server.PHOTO_SEARCH_KINDS);
  });
});

describe('the rules, as the server’s', () => {
  it('cleans and compares the words searched for alike', () => {
    for (const value of ['  sun  set ', 'a<b>c</b>d', 'line\nbreak', 'x'.repeat(80), '', 7, null, 'Família']) {
      expect(mock.cleanSearchText(value)).toBe(server.cleanSearchText(value));
      expect(mock.searchKey(value)).toBe(server.searchKey(value));
    }
    for (const [label, q] of [
      ['Sagrada Família', 'familia'],
      ['Sunny days in Vietnam', 'vietnam sun'],
      ['Sunny days', 'rain'],
      ['anything', '   '],
    ]) {
      expect(mock.matchesSearch(label, q)).toBe(server.matchesSearch(label, q));
    }
  });

  it('reads a photo list’s search filters alike', () => {
    for (const query of [
      {},
      { tag: '#Sunset' },
      { tag: '   ' },
      { q: 'morning' },
      { q: '' },
      { momentKind: 'SAFARI' },
      { momentKind: 'SKYDIVE' },
      { oneShot: 'lion' },
      { oneShot: 'unicorn' },
      { tag: 'x'.repeat(40), q: 'sun' },
    ]) {
      expect(mock.parsePhotoSearchFilters(query)).toEqual(server.parsePhotoSearchFilters(query));
    }
  });

  it('counts a map’s tags alike', () => {
    for (const rows of [
      [],
      [
        { tag: 'Sunset', count: 1 },
        { tag: 'sunset', count: 2 },
        { tag: 'Beach', count: 3 },
      ],
      [
        { tag: 'Beach', count: 2 },
        { tag: 'beach', count: 2 },
        { tag: 'Food', count: 4 },
      ],
    ]) {
      expect(mock.mapTagCounts(rows)).toEqual(server.mapTagCounts(rows));
    }
  });

  it('reads tagging and renaming alike (the mock takes its own ids)', () => {
    for (const body of [
      { tag: 'Sunset', photoIds: [UUID, UUID, OTHER] },
      { tag: '', photoIds: [UUID] },
      { tag: 'Sunset', photoIds: [] },
      { tag: 'Sunset', photoIds: Array(501).fill(UUID) },
      { tag: 'Sunset', photoIds: 'all' },
      null,
    ]) {
      expect(mock.parseTagPhotos(body)).toEqual(server.parseTagPhotos(body));
    }
    // The store's photo ids aren't UUIDs
    expect(mock.parseTagPhotos({ tag: 'x', photoIds: ['photo-dam'] })).toEqual({ ok: true, value: { tag: 'x', photoIds: ['photo-dam'] } });
    for (const body of [{ from: 'golden hour', to: '#Dusk' }, { from: '', to: 'x' }, { from: 'x' }, null]) {
      expect(mock.parseTagRename(body)).toEqual(server.parseTagRename(body));
    }
  });

  it('finds the same things', () => {
    const facts = {
      tags: [
        { tag: 'sunset', count: 3 },
        { tag: 'sunrise', count: 1 },
      ],
      countries: [
        { code: 'VN', name: 'Vietnam', count: 4 },
        { code: 'SR', name: 'Suriname', count: 0 },
      ],
      landmarks: [{ id: 'l1', name: 'Sun Temple', count: 2 }],
      trips: [{ id: 't1', title: 'Sunny days in Vietnam', count: 5 }],
      years: [
        { year: 2019, count: 3 },
        { year: 2021, count: 1 },
        { year: 1999, count: 2 },
      ],
      moments: [{ kind: 'SAFARI', label: 'A safari', count: 2 }],
      oneShots: [{ key: 'lion', name: 'A lion', count: 1 }],
      captions: 2,
    };
    for (const q of ['sun', 'viet', '20', '2021', 'safari', 'lion', '', 'nothing here']) {
      expect(mock.photoSearchResults(q, facts)).toEqual(server.photoSearchResults(q, facts));
    }
    expect(mock.photoSearchResults('sun', { ...facts, captions: 0 })).toEqual(server.photoSearchResults('sun', { ...facts, captions: 0 }));
  });
});
