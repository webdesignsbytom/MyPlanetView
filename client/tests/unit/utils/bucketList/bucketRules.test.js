// @vitest-environment node
// The bucket list's rules (docs/API.md "Bucket list"): the client's copy (the progress and the
// next reward) answers as the server's.
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/bucketList/bucketRules';
import * as server from '../../../../../server/src/utils/bucketList.js';

describe('the limits', () => {
  it('are the server’s', () => {
    for (const name of ['BUCKET_TITLE_MAX', 'BUCKET_NOTES_MAX', 'BUCKET_ITEMS_MAX', 'BUCKET_LIST_MIN']) expect(client[name], name).toBe(server[name]);
  });
});

describe('how far a list is', () => {
  it('counts as the server does, from items done or with a moment', () => {
    const items = [{ done: true }, { done: false }, { moment: { id: 'm' } }, { moment: null }];
    expect(client.bucketProgress(items)).toEqual({ items: 4, done: 2 });
    expect(client.bucketProgress([{ moment: { id: 'm' } }, { moment: null }])).toEqual(server.bucketProgress([{ moment: { id: 'm' } }, { moment: null }]));
  });
});

describe('the year a tick counts for', () => {
  // Days and times as text or as dates: both read alike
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
});
