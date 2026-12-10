// @vitest-environment node
// The bucket list's words: how far it is, where a thing is, when and where it was done, the
// next reward, and what goes with a shared picture.
import { describe, expect, it } from 'vitest';
import { bucketDoneWords, bucketPlaceWords, bucketProgressWords, bucketRewardWords, bucketShareText } from '@/utils/bucketList/bucketWords';

describe('bucketProgressWords', () => {
  it('says how many are done', () => {
    expect(bucketProgressWords({ items: 0, done: 0 })).toBe('Nothing on the list yet');
    expect(bucketProgressWords({ items: 12, done: 3 })).toBe('3 of 12 done');
    expect(bucketProgressWords({ items: 12, done: 12 })).toBe('All 12 done');
    expect(bucketProgressWords({ items: 1, done: 1 })).toBe('The one thing on it, done');
  });
});

describe('bucketPlaceWords', () => {
  it('names the landmark and its country, else the country, else nothing', () => {
    expect(bucketPlaceWords({ landmark: { name: 'Mount Kilimanjaro' }, countryCode: 'TZ' })).toBe('Mount Kilimanjaro, Tanzania');
    expect(bucketPlaceWords({ landmark: null, countryCode: 'IS' })).toBe('Iceland');
    expect(bucketPlaceWords({ landmark: null, countryCode: null })).toBe('');
  });
});

describe('bucketDoneWords', () => {
  it('says when and where', () => {
    expect(bucketDoneWords({ happenedOn: '2024-03-01', datePrecision: 'MONTH', countryCode: 'KE' })).toBe('March 2024 · Kenya');
    expect(bucketDoneWords({ happenedOn: null, countryCode: 'KE', placeName: 'Maasai Mara' })).toBe('Maasai Mara, Kenya');
    expect(bucketDoneWords({ happenedOn: '2019', datePrecision: 'YEAR', countryCode: null })).toBe('2019');
    expect(bucketDoneWords(null)).toBe('');
  });
});

describe('bucketRewardWords', () => {
  it('names half way and all done, and calls a count the next badge', () => {
    expect(bucketRewardWords({ key: 'bucket-half', left: 3 })).toBe('3 more for Half way');
    expect(bucketRewardWords({ key: 'bucket-all', left: 1 })).toBe('1 more for All done');
    expect(bucketRewardWords({ key: 'bucket-10', left: 2 })).toBe('2 more for the next badge');
    expect(bucketRewardWords(null)).toBe('');
  });
});

describe('bucketShareText', () => {
  it('says what was ticked off and how far the list is', () => {
    expect(bucketShareText({ title: 'Swim with dolphins' }, { items: 8, done: 3 })).toBe('Ticked off my bucket list: Swim with dolphins! That’s 3 of 8 things on my list.');
    expect(bucketShareText({ title: 'Swim with dolphins' })).toBe('Ticked off my bucket list: Swim with dolphins!');
  });
});
