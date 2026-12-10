// The bucket list's rules (docs/API.md "Bucket list"): an item's input, a new order, how far a
// list is, and its badges and their stories.
import { describe, expect, it } from 'vitest';
import {
  BUCKET_LIST_MIN,
  BUCKET_NOTES_MAX,
  BUCKET_TITLE_MAX,
  bucketAllNeed,
  bucketHalfNeed,
  bucketProgress,
  bucketYears,
  parseBucketItemInput,
  parseBucketOrder,
  tickYear,
} from '../src/utils/bucketList.js';
import { badgeProgress, bucketYearKey, parseBucketYearKey } from '../src/utils/badges.js';
import { badgeStory, bucketItems, storyBadge } from '../src/utils/badgeStories.js';
import { BUCKET_MOMENT_KIND, isMomentKind } from '../src/utils/constants/momentKinds.js';

const LANDMARK = '0b8d3f52-3a43-5b6a-9a2f-6c1d2e3f4a5b';
const bucketBadges = (bucket, extra = {}) => Object.fromEntries(badgeProgress({ bucket, ...extra }).filter((b) => b.group === 'bucket').map((b) => [b.key, b]));

describe('an item’s input', () => {
  it('takes a title, a note and a place', () => {
    expect(parseBucketItemInput({ title: '  Swim with dolphins ', notes: 'Somewhere warm', countryCode: 'MX', landmarkId: LANDMARK })).toEqual({
      ok: true,
      value: { title: 'Swim with dolphins', notes: 'Somewhere warm', countryCode: 'MX', landmarkId: LANDMARK },
    });
  });

  it('needs a title, cut to its length', () => {
    expect(parseBucketItemInput({})).toEqual({ ok: false });
    expect(parseBucketItemInput({ title: '   ' })).toEqual({ ok: false });
    expect(parseBucketItemInput({ title: 7 })).toEqual({ ok: false });
    expect(parseBucketItemInput({ title: 'x'.repeat(200) }).value.title).toHaveLength(BUCKET_TITLE_MAX);
    expect(parseBucketItemInput({ title: 'A', notes: 'y'.repeat(2000) }).value.notes).toHaveLength(BUCKET_NOTES_MAX);
  });

  it('has no place unless one is given, and clears one sent as null or empty', () => {
    expect(parseBucketItemInput({ title: 'Learn to dive' }).value).toEqual({ title: 'Learn to dive' });
    expect(parseBucketItemInput({ countryCode: null, landmarkId: '', notes: '' }, { partial: true }).value).toEqual({
      countryCode: null,
      landmarkId: null,
      notes: null,
    });
  });

  it('changes only what’s sent', () => {
    expect(parseBucketItemInput({ notes: 'Later' }, { partial: true })).toEqual({ ok: true, value: { notes: 'Later' } });
    expect(parseBucketItemInput({}, { partial: true })).toEqual({ ok: true, value: {} });
  });

  it('refuses a place that isn’t two capital letters, or a landmark that isn’t an id', () => {
    expect(parseBucketItemInput({ title: 'A', countryCode: 'mx' }).ok).toBe(false);
    expect(parseBucketItemInput({ title: 'A', countryCode: 'MEX' }).ok).toBe(false);
    expect(parseBucketItemInput({ title: 'A', landmarkId: 'eiffel' }).ok).toBe(false);
    expect(parseBucketItemInput({ title: 'A', notes: 3 }).ok).toBe(false);
  });
});

describe('a new order', () => {
  it('takes every item once', () => {
    expect(parseBucketOrder(['b', 'a', 'c'], ['a', 'b', 'c'])).toEqual(['b', 'a', 'c']);
  });

  it('refuses one missing, repeated or unknown', () => {
    expect(parseBucketOrder(['a', 'b'], ['a', 'b', 'c'])).toBeNull();
    expect(parseBucketOrder(['a', 'a', 'b'], ['a', 'b', 'c'])).toBeNull();
    expect(parseBucketOrder(['a', 'b', 'd'], ['a', 'b', 'c'])).toBeNull();
    expect(parseBucketOrder('a,b,c', ['a', 'b', 'c'])).toBeNull();
  });
});

describe('how far a list is', () => {
  it('counts the items and those done', () => {
    expect(bucketProgress([{ done: true }, { done: false }, { moment: { id: 'm' } }, { moment: null }])).toEqual({ items: 4, done: 2 });
  });

  it('asks half and all of a list of at least ten', () => {
    expect(BUCKET_LIST_MIN).toBe(10);
    expect(bucketHalfNeed(2)).toBe(5);
    expect(bucketHalfNeed(13)).toBe(7);
    expect(bucketAllNeed(4)).toBe(10);
    expect(bucketAllNeed(30)).toBe(30);
  });
});

describe('the bucket list’s badges', () => {
  it('earns the first thing done, then more as it goes', () => {
    const badges = bucketBadges({ items: 3, done: 1 });
    expect(badges['bucket-1']).toMatchObject({ earned: true, have: 1, need: 1 });
    expect(badges['bucket-5']).toMatchObject({ earned: false, have: 1, need: 5 });
    expect(Object.keys(badges)).toEqual(['bucket-1', 'bucket-5', 'bucket-10', 'bucket-25', 'bucket-50', 'bucket-100', 'bucket-half', 'bucket-all']);
  });

  it('never calls two things written and done a whole list', () => {
    const badges = bucketBadges({ items: 2, done: 2 });
    expect(badges['bucket-half']).toMatchObject({ earned: false, have: 2, need: 5 });
    expect(badges['bucket-all']).toMatchObject({ earned: false, have: 2, need: 10 });
  });

  it('earns half way and all done on a list of ten or more', () => {
    expect(bucketBadges({ items: 12, done: 6 })['bucket-half']).toMatchObject({ earned: true, need: 6 });
    expect(bucketBadges({ items: 12, done: 6 })['bucket-all']).toMatchObject({ earned: false, need: 12 });
    expect(bucketBadges({ items: 12, done: 12 })['bucket-all']).toMatchObject({ earned: true, need: 12 });
  });

  it('counts nothing on a map with no list', () => {
    expect(Object.values(bucketBadges(undefined)).every((b) => !b.earned)).toBe(true);
  });
});

describe('a bucket list badge’s story', () => {
  const ticks = [
    { bucketItemId: 'b', title: 'See the Northern Lights', countryCode: 'IS', happenedOn: new Date('2024-02-01'), datePrecision: 'MONTH', createdAt: new Date('2026-12-01') },
    { bucketItemId: 'a', title: 'Swim with dolphins', countryCode: 'MX', happenedOn: new Date('2019-07-14'), datePrecision: 'DAY', createdAt: new Date('2026-12-02') },
    { bucketItemId: 'c', title: 'Learn to dive', countryCode: 'EG', happenedOn: null, datePrecision: null, createdAt: new Date('2026-12-03') },
  ];

  it('lists the things done in the order done, undated by the day ticked', () => {
    expect(bucketItems(ticks).map((t) => t.itemId)).toEqual(['a', 'b', 'c']);
    expect(bucketItems(ticks)[0]).toEqual({ itemId: 'a', title: 'Swim with dolphins', code: 'MX', on: '2019-07-14', datePrecision: 'DAY', year: 2019 });
  });

  it('keeps a hidden tick’s day and place from anyone below editor, ordering it by the day ticked', () => {
    const hidden = ticks.map((t) => (t.bucketItemId === 'a' ? { ...t, hidden: true } : t));
    expect(bucketItems(hidden).map((t) => t.itemId)).toEqual(['a', 'b', 'c']);
    const asViewer = bucketItems(hidden, { includeHidden: false });
    expect(asViewer.map((t) => t.itemId)).toEqual(['b', 'a', 'c']);
    expect(asViewer[1]).toEqual({ itemId: 'a', title: 'Swim with dolphins', code: null, on: null, datePrecision: null, year: null });
  });

  it('names the first thing done as the one that earned the first badge', () => {
    const story = badgeStory('bucket-1', { bucket: bucketItems(ticks), bucketListSize: 3 });
    expect(story).toMatchObject({ kind: 'bucket', need: 1, have: 1, earnedWith: 0 });
    expect(story.items.map((t) => t.itemId)).toEqual(['a']);
  });

  it('asks all of the list for all done, with at least ten on it', () => {
    expect(badgeStory('bucket-all', { bucket: bucketItems(ticks), bucketListSize: 3 })).toMatchObject({ need: 10, have: 3, earnedWith: null });
  });
});

describe('a badge for each year with something ticked off', () => {
  const ticks = [
    { bucketItemId: 'b', title: 'See the Northern Lights', happenedOn: new Date('2024-02-01'), datePrecision: 'MONTH', createdAt: new Date('2026-12-01') },
    { bucketItemId: 'a', title: 'Swim with dolphins', happenedOn: new Date('2019-07-14'), datePrecision: 'DAY', createdAt: new Date('2026-12-02') },
    { bucketItemId: 'd', title: 'Ride a camel', happenedOn: new Date('2019-01-01'), datePrecision: 'YEAR', createdAt: new Date('2026-12-02') },
    { bucketItemId: 'c', title: 'Learn to dive', happenedOn: null, datePrecision: null, createdAt: new Date('2026-12-03') },
  ];

  it('counts a tick for the year of its day, else the year it was ticked off', () => {
    expect(ticks.map(tickYear)).toEqual([2024, 2019, 2019, 2026]);
    expect(bucketYears(ticks)).toEqual([2019, 2024, 2026]);
  });

  it('leaves a hidden tick’s year out below editor', () => {
    const hidden = ticks.map((t) => (t.bucketItemId === 'b' ? { ...t, hidden: true } : t));
    expect(bucketYears(hidden)).toEqual([2019, 2024, 2026]);
    expect(bucketYears(hidden, { includeHidden: false })).toEqual([2019, 2026]);
  });

  it('earns one for each year, oldest first, after the list’s own badges', () => {
    const badges = badgeProgress({ bucket: { items: 4, done: 4, years: [2019, 2024, 2026] } }).filter((b) => b.group === 'bucket');
    expect(badges.map((b) => b.key).slice(-3)).toEqual(['bucket-year-2019', 'bucket-year-2024', 'bucket-year-2026']);
    expect(badges.at(-1)).toEqual({ key: 'bucket-year-2026', group: 'bucket', year: 2026, have: 1, need: 1, earned: true });
  });

  it('keeps listing a year awarded once its tick comes off', () => {
    const badges = bucketBadges({ items: 4, done: 1, years: [2024] }, { keepYears: [2019, 2024] });
    expect(badges['bucket-year-2019']).toMatchObject({ have: 0, need: 1, earned: false });
    expect(badges['bucket-year-2024']).toMatchObject({ earned: true });
  });

  it('has none with nothing ticked off', () => {
    expect(Object.keys(bucketBadges({ items: 3, done: 0, years: [] })).some((key) => key.startsWith('bucket-year-'))).toBe(false);
  });

  it('reads a year from its key, and nothing from any other key', () => {
    expect(bucketYearKey(2019)).toBe('bucket-year-2019');
    expect(parseBucketYearKey('bucket-year-2019')).toBe(2019);
    expect(parseBucketYearKey('bucket-1')).toBeNull();
    expect(parseBucketYearKey('bucket-year-19')).toBeNull();
    expect(storyBadge('bucket-year-2019')).toEqual({ key: 'bucket-year-2019', group: 'bucket', measure: 'bucketYear', year: 2019, need: 1 });
    expect(storyBadge('bucket-year-2019', { traveller: true })).toBeNull();
  });

  it('tells its story with everything ticked off that year, the first earning it', () => {
    const story = badgeStory('bucket-year-2019', { bucket: bucketItems(ticks), bucketListSize: 4 });
    expect(story).toMatchObject({ key: 'bucket-year-2019', kind: 'bucket', measure: 'bucketYear', year: 2019, need: 1, have: 1, earnedWith: 0 });
    expect(story.items.map((t) => t.itemId)).toEqual(['d', 'a']);
  });

  it('shows no hidden tick in a year’s story below editor', () => {
    const hidden = ticks.map((t) => (t.bucketItemId === 'a' ? { ...t, hidden: true } : t));
    const story = badgeStory('bucket-year-2019', { bucket: bucketItems(hidden, { includeHidden: false }), bucketListSize: 4 });
    expect(story.items.map((t) => t.itemId)).toEqual(['d']);
  });
});

describe('a bucket list tick’s kind', () => {
  it('is a moment kind of its own', () => {
    expect(BUCKET_MOMENT_KIND).toBe('BUCKET_LIST');
    expect(isMomentKind('BUCKET_LIST')).toBe(true);
  });
});
