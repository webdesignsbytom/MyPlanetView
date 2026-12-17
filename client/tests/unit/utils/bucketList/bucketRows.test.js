// The bucket list page's list (src/utils/bucketList/bucketRows.js; 16 Dec 2026, the user's
// design): its filters, and each row's picture, place and day.
import { describe, expect, it } from 'vitest';
import { BUCKET_FILTERS, emptyFilterWords, filterCounts, itemsShown, rowDay, rowPictures, rowPlace } from '@/utils/bucketList/bucketRows';

const item = (id, extra = {}) => ({ id, title: id, notes: null, countryCode: null, landmark: null, done: false, moment: null, ...extra });
const tick = (extra = {}) => ({ id: 'mo', happenedOn: '2019-04-14', datePrecision: 'DAY', countryCode: null, landmark: null, photos: [], ...extra });

describe('the filters', () => {
  const items = [item('a', { done: true, moment: tick() }), item('b'), item('c'), item('d', { done: true, moment: tick() })];

  it('are all, to do and completed, in that order', () => {
    expect(BUCKET_FILTERS.map((f) => f.label)).toEqual(['All', 'To do', 'Completed']);
  });

  it('count what each shows', () => {
    expect(filterCounts(items)).toEqual({ all: 4, todo: 2, done: 2 });
    expect(filterCounts([])).toEqual({ all: 0, todo: 0, done: 0 });
  });

  it('show the things in the list’s order', () => {
    expect(itemsShown(items, 'all').map((it) => it.id)).toEqual(['a', 'b', 'c', 'd']);
    expect(itemsShown(items, 'todo').map((it) => it.id)).toEqual(['b', 'c']);
    expect(itemsShown(items, 'done').map((it) => it.id)).toEqual(['a', 'd']);
  });

  it('say so when they have nothing', () => {
    expect(emptyFilterWords('todo')).toBe('Everything on the list is done.');
    expect(emptyFilterWords('done')).toBe('Nothing ticked off yet.');
  });
});

describe('a row', () => {
  it('pictures its tick’s first photo, then its place’s poster, else nothing', () => {
    const photos = [{ id: 'p1', thumbUrl: 'thumb-1.jpg', displayUrl: 'display-1.jpg' }, { id: 'p2', thumbUrl: 'thumb-2.jpg' }];
    const poster = { kind: 'poster', poster: { name: 'fr-paris-riverside', ratio: '1024/1536' } };
    expect(rowPictures(item('a', { countryCode: 'FR', done: true, moment: tick({ photos }) }))).toEqual([{ kind: 'photo', src: 'thumb-1.jpg' }, poster]);
    expect(rowPictures(item('b', { countryCode: 'FR' }))).toEqual([poster]);
    // Ticked somewhere, with no place of its own
    expect(rowPictures(item('c', { done: true, moment: tick({ countryCode: 'IS' }) })).map((p) => p.kind)).toEqual(['poster']);
    expect(rowPictures(item('d'))).toEqual([]);
  });

  it('says where it is, else where it was ticked off', () => {
    expect(rowPlace(item('a', { countryCode: 'FR', landmark: { id: 'l', name: 'Eiffel Tower' } }))).toBe('Eiffel Tower, France');
    expect(rowPlace(item('b', { done: true, moment: tick({ countryCode: 'IS', placeName: 'Reykjavík' }) }))).toBe('Reykjavík, Iceland');
    expect(rowPlace(item('c'))).toBe('');
  });

  it('gives the day it was done, never one for a thing still to do', () => {
    expect(rowDay(item('a', { done: true, moment: tick() }))).toBe('14 Apr 2019');
    expect(rowDay(item('b', { done: true, moment: tick({ happenedOn: '2024-03-01', datePrecision: 'MONTH' }) }))).toBe('March 2024');
    expect(rowDay(item('c', { done: true, moment: tick({ happenedOn: null, datePrecision: null }) }))).toBe('');
    expect(rowDay(item('d'))).toBe('');
  });
});
