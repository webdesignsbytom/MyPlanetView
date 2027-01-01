// The photo album's search (src/utils/photos/photoSearch.js; docs/API.md "Photo tags and search"):
// what a search finds becomes filters on the album's list. The numbers are the
// server's (server/src/utils/photoSearch.js).
import { describe, expect, it } from 'vitest';
import {
  chooseFilter,
  dropFilter,
  filterWords,
  filtersTitle,
  groupResults,
  listFilters,
  photoCountWords,
  resultWords,
  searchShowSource,
  tagFilter,
  taggedWords,
} from '@/utils/photos/photoSearch';
import * as client from '@/utils/photos/photoSearch';
import * as server from '../../../../../server/src/utils/photoSearch.js';
import * as serverTags from '../../../../../server/src/utils/photoTags.js';

describe('the numbers', () => {
  it('are the server’s', () => {
    expect(client.PHOTO_SEARCH_KINDS).toEqual(server.PHOTO_SEARCH_KINDS);
    expect(client.PHOTO_SEARCH_MAX).toBe(server.PHOTO_SEARCH_MAX);
    expect(client.TAG_PHOTOS_MAX).toBe(server.TAG_PHOTOS_MAX);
    expect(client.PHOTO_TAG_MAX).toBe(serverTags.PHOTO_TAG_MAX);
    expect(Object.keys(client.SEARCH_KIND_HEADINGS)).toEqual(server.PHOTO_SEARCH_KINDS);
  });
});

const sunset = { kind: 'tag', value: 'sunset', label: 'sunset', count: 3 };
const france = { kind: 'country', value: 'FR', label: 'France', count: 9 };

describe('the words', () => {
  it('counts photos, and says what a result and a filter are', () => {
    expect(photoCountWords(1)).toBe('1 photo');
    expect(photoCountWords(1234)).toBe('1,234 photos');
    expect(resultWords(sunset)).toBe('sunset');
    expect(resultWords({ kind: 'caption', value: 'sun', label: 'sun' })).toBe('“sun” in a caption');
    expect(filterWords(tagFilter('sunset'))).toBe('Tag: sunset');
    expect(filterWords({ kind: 'caption', value: 'sun', label: 'sun' })).toBe('Caption: “sun”');
    expect(filterWords({ kind: 'oneShot', value: 'lion', label: 'A lion' })).toBe('One Shot: A lion');
  });

  it('says what tagging did', () => {
    expect(taggedWords({ tag: 'sunset', tagged: 12 })).toBe('12 photos tagged “sunset”.');
    expect(taggedWords({ tag: 'sunset', tagged: 1, already: 2, full: 1 })).toBe(
      '1 photo tagged “sunset”. 2 photos had it already. 1 photo had 20 tags, the most a photo can have.',
    );
  });

  it('titles a slideshow of the filters', () => {
    expect(filtersTitle([tagFilter('sunset'), { kind: 'country', value: 'FR', label: 'France' }, { kind: 'caption', value: 'sea', label: 'sea' }])).toBe(
      'sunset, France, “sea”',
    );
  });
});

describe('choosing filters', () => {
  it('keeps one of each kind, a new one in its place', () => {
    let filters = chooseFilter([], sunset);
    filters = chooseFilter(filters, france);
    expect(filters).toEqual([
      { kind: 'tag', value: 'sunset', label: 'sunset' },
      { kind: 'country', value: 'FR', label: 'France' },
    ]);
    filters = chooseFilter(filters, { kind: 'tag', value: 'Food', label: 'Food', count: 1 });
    expect(filters.map((f) => f.value)).toEqual(['Food', 'FR']);
    expect(dropFilter(filters, 'tag')).toEqual([{ kind: 'country', value: 'FR', label: 'France' }]);
  });

  it('turns them into a photo list’s filters, a year into its days', () => {
    expect(listFilters([])).toEqual({ country: undefined, tripId: undefined, search: null });
    expect(
      listFilters([
        tagFilter('sunset'),
        { kind: 'country', value: 'FR' },
        { kind: 'trip', value: 't1' },
        { kind: 'year', value: '2019' },
        { kind: 'caption', value: 'sea' },
        { kind: 'landmark', value: 'lm1' },
        { kind: 'moment', value: 'SAFARI' },
        { kind: 'oneShot', value: 'lion' },
      ]),
    ).toEqual({
      country: 'FR',
      tripId: 't1',
      search: { tag: 'sunset', q: 'sea', landmark: 'lm1', shotFrom: '2019-01-01', shotTo: '2020-01-01', momentKind: 'SAFARI', oneShot: 'lion' },
    });
  });

  it('makes a slideshow’s source of them (its country goes to the slideshow itself)', () => {
    expect(searchShowSource({ mapId: 'm1' }, [tagFilter('sunset'), { kind: 'country', value: 'FR' }])).toEqual({ mapId: 'm1', search: { tag: 'sunset' } });
    expect(searchShowSource({ shareCode: 'ABC' }, [{ kind: 'trip', value: 't1' }])).toEqual({ shareCode: 'ABC', tripId: 't1' });
  });

  it('groups the results by kind, in the server’s order, under their headings', () => {
    const groups = groupResults([france, sunset, { kind: 'tag', value: 'sunrise', label: 'sunrise', count: 1 }]);
    expect(groups.map((g) => [g.kind, g.heading, g.results.length])).toEqual([
      ['tag', 'Tags', 2],
      ['country', 'Places', 1],
    ]);
    expect(groupResults([])).toEqual([]);
  });
});
