// @vitest-environment node
// The bucket list's rules (docs/API.md "Bucket list"): the client's copy (mock mode, the
// progress and the next reward) answers as the server's.
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/bucketList/bucketRules';
import * as server from '../../../../../server/src/utils/bucketList.js';

const LANDMARK = '0b8d3f52-3a43-5b6a-9a2f-6c1d2e3f4a5b';

describe('the limits', () => {
  it('are the server’s', () => {
    for (const name of ['BUCKET_TITLE_MAX', 'BUCKET_NOTES_MAX', 'BUCKET_ITEMS_MAX', 'BUCKET_LIST_MIN']) expect(client[name], name).toBe(server[name]);
  });
});

describe('parseBucketItemInput', () => {
  const bodies = [
    { title: 'Swim with dolphins' },
    { title: '  <b>Climb</b> Kilimanjaro  ', countryCode: 'TZ', landmarkId: LANDMARK, notes: 'In the dry season' },
    { title: 'x'.repeat(200), notes: 'y'.repeat(1200) },
    { title: '' },
    { title: 7 },
    {},
    { title: 'Somewhere', countryCode: 'fr' },
    { title: 'Somewhere', countryCode: '' },
    { title: 'Somewhere', landmarkId: 'not-an-id' },
    { title: 'Somewhere', landmarkId: null, countryCode: null, notes: null },
    { title: 'Somewhere', notes: 12 },
  ];

  it('reads every body as the server does, whole or as a change', () => {
    for (const body of bodies) {
      expect(client.parseBucketItemInput(body), JSON.stringify(body)).toEqual(server.parseBucketItemInput(body));
      expect(client.parseBucketItemInput(body, { partial: true }), JSON.stringify(body)).toEqual(server.parseBucketItemInput(body, { partial: true }));
    }
  });

  it('cuts the title and notes, and clears what’s sent empty', () => {
    expect(client.parseBucketItemInput({ title: 'x'.repeat(200) }).value.title).toHaveLength(120);
    expect(client.parseBucketItemInput({ title: 'a', countryCode: '', landmarkId: '' }).value).toEqual({ title: 'a', countryCode: null, landmarkId: null });
  });

  it('takes another kind of landmark id when told how to tell one (the mock’s words)', () => {
    expect(client.parseBucketItemInput({ title: 'Petra', landmarkId: 'lm-petra' })).toEqual({ ok: false });
    expect(client.parseBucketItemInput({ title: 'Petra', landmarkId: 'lm-petra' }, { isId: (id) => id.startsWith('lm-') })).toEqual({
      ok: true,
      value: { title: 'Petra', landmarkId: 'lm-petra' },
    });
  });
});

describe('parseBucketOrder', () => {
  it('takes every item once, as the server does', () => {
    const ids = ['a', 'b', 'c'];
    for (const order of [['c', 'a', 'b'], ['a', 'b'], ['a', 'a', 'b'], ['a', 'b', 'z'], 'abc', null]) {
      expect(client.parseBucketOrder(order, ids), JSON.stringify(order)).toEqual(server.parseBucketOrder(order, ids));
    }
  });
});

describe('how far a list is', () => {
  it('counts as the server does, from items done or with a moment', () => {
    const items = [{ done: true }, { done: false }, { moment: { id: 'm' } }, { moment: null }];
    expect(client.bucketProgress(items)).toEqual({ items: 4, done: 2 });
    expect(client.bucketProgress([{ moment: { id: 'm' } }, { moment: null }])).toEqual(server.bucketProgress([{ moment: { id: 'm' } }, { moment: null }]));
  });

  it('asks half and all of a list as the server does', () => {
    for (const items of [0, 1, 8, 9, 10, 11, 25, 500]) {
      expect(client.bucketHalfNeed(items), `half of ${items}`).toBe(server.bucketHalfNeed(items));
      expect(client.bucketAllNeed(items), `all of ${items}`).toBe(server.bucketAllNeed(items));
    }
  });
});

describe('the year a tick counts for', () => {
  // The mock keeps days and times as text, the server as dates: both read alike
  const ticks = [
    { happenedOn: '2024-02-01', createdAt: '2026-12-01T10:00:00.000Z' },
    { happenedOn: '2019-01-01', createdAt: '2026-12-02T10:00:00.000Z', hidden: true },
    { happenedOn: null, createdAt: '2026-12-31T23:30:00.000Z' },
    { happenedOn: new Date('2019-07-14'), createdAt: new Date('2026-12-03') },
  ];

  it('is its day\'s, else the year it was ticked, as the server reads it', () => {
    for (const tick of ticks) expect(client.tickYear(tick), JSON.stringify(tick)).toBe(server.tickYear(tick));
    expect(ticks.map(client.tickYear)).toEqual([2024, 2019, 2026, 2019]);
  });

  it('lists the years oldest first, a hidden tick\'s only for editors, as the server does', () => {
    expect(client.bucketYears(ticks)).toEqual(server.bucketYears(ticks));
    expect(client.bucketYears(ticks, { includeHidden: false })).toEqual(server.bucketYears(ticks, { includeHidden: false }));
    expect(client.bucketYears(ticks, { includeHidden: false })).toEqual([2019, 2024, 2026]);
  });
});

describe('nextBucketReward', () => {
  it('starts with the first thing done', () => {
    expect(client.nextBucketReward({ items: 3, done: 0 })).toEqual({ key: 'bucket-1', need: 1, left: 1 });
  });

  it('names half way before the count it ties with', () => {
    expect(client.nextBucketReward({ items: 8, done: 2 })).toEqual({ key: 'bucket-half', need: 5, left: 3 });
    expect(client.nextBucketReward({ items: 8, done: 6 })).toEqual({ key: 'bucket-all', need: 10, left: 4 });
  });

  it('follows a long list: half of it, then the counts, then all of it', () => {
    expect(client.nextBucketReward({ items: 40, done: 12 })).toEqual({ key: 'bucket-half', need: 20, left: 8 });
    expect(client.nextBucketReward({ items: 40, done: 30 })).toEqual({ key: 'bucket-all', need: 40, left: 10 });
  });

  it('has nothing left once every count is past and the list is done', () => {
    expect(client.nextBucketReward({ items: 100, done: 100 })).toBeNull();
  });
});
