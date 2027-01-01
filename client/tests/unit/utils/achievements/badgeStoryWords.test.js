import { describe, expect, it } from 'vitest';
import {
  ordinal,
  photoHeadline,
  storyItemName,
  storyItemWhen,
  storyItemWhere,
  storyLabel,
  storyListHeading,
  storyShortfall,
} from '@/utils/achievements/badgeStoryWords';

const places = (measure, codes, extra = {}) => ({
  measure,
  kind: 'places',
  need: codes.length,
  have: codes.length,
  items: codes.map((code, i) => ({ code, on: `2020-0${i + 1}-01` })),
  earnedWith: codes.length - 1,
  ...extra,
});

describe('ordinal', () => {
  it('says the first ten in words, then in figures with their endings', () => {
    expect([1, 2, 3, 10].map(ordinal)).toEqual(['first', 'second', 'third', 'tenth']);
    expect([11, 12, 13, 21, 22, 23, 25, 101, 111, 1000].map(ordinal)).toEqual(['11th', '12th', '13th', '21st', '22nd', '23rd', '25th', '101st', '111th', '1,000th']);
  });
});

describe('a story’s label for the one that earned it', () => {
  it('names the count it reached, never a sentence round the place', () => {
    expect(storyLabel(places('countries', ['GB', 'IE', 'US', 'NL', 'ES', 'FR', 'PT', 'GR', 'TR', 'MA']))).toBe('Your tenth country');
    expect(storyLabel(places('countries', ['GB']))).toBe('Your first country');
    expect(storyLabel(places('countries', ['GB']), { name: 'Ann' })).toBe('Ann’s first country');
    expect(storyLabel(places('continent', ['MA'], { continent: 'AFRICA' }))).toBe('Your first country in Africa');
    expect(storyLabel({ ...places('inhabitedContinents', ['FR', 'JP']), items: [{ code: 'FR', continent: 'EUROPE' }, { code: 'BR', continent: 'SOUTH_AMERICA' }] })).toBe(
      'Your sixth continent: South America',
    );
    expect(storyLabel(places('place', ['AQ'], { code: 'AQ' }))).toBe('You made it to');
    expect(storyLabel(places('place', ['AQ'], { code: 'AQ' }), { name: 'Bo' })).toBe('Bo made it to');
    expect(storyLabel(places('region', ['GB', 'IE'], { region: 'british-isles' }))).toBe('The last of the British Isles');
    expect(storyLabel(places('allCountries', ['FR']))).toBe('The last country on the map');
  });

  it('labels stamps, medals, One Shots and themes', () => {
    const one = (measure, kind, item, extra = {}) => ({ measure, kind, need: 1, have: 1, items: [item], earnedWith: 0, ...extra });
    expect(storyLabel({ ...one('landmarks', 'stamps', { name: 'Eiffel Tower' }), need: 10, items: Array(10).fill({ name: 'X' }), earnedWith: 9 })).toBe('Your tenth passport stamp');
    expect(storyLabel({ ...one('unesco', 'stamps', {}), need: 25, items: Array(25).fill({}), earnedWith: 24 })).toBe('Your 25th World Heritage Site');
    expect(storyLabel(one('collection', 'stamps', {}, { place: 'IE', tier: 'bronze' }))).toBe('Won Ireland’s bronze');
    expect(storyLabel(one('oneShotsWildlife', 'oneShots', { itemKey: 'puffin' }))).toBe('Your first animal');
    expect(storyLabel(one('oneShotsWonders', 'oneShots', {}))).toBe('Your first wonder of nature');
    expect(storyLabel(one('oneShotsJourneys', 'oneShots', {}))).toBe('Your first great journey');
    expect(storyLabel({ ...one('bigFive', 'oneShots', {}), need: 5, items: Array(5).fill({}), earnedWith: 4 })).toBe('The last of the Big Five');
    expect(storyLabel({ ...one('capitals', 'capitals', {}), need: 5, items: Array(5).fill({ key: 'Q90' }), earnedWith: 4 })).toBe('Your fifth capital city');
    expect(storyLabel({ ...one('capitals', 'capitals', {}), need: 25, items: Array(25).fill({ key: 'Q90' }), earnedWith: 24 }, { name: 'Ann' })).toBe('Ann’s 25th capital city');
  });

  it('labels the bucket list’s ticks: the count reached, half way and the last', () => {
    const ticks = (measure, n, extra = {}) => ({ measure, kind: 'bucket', need: n, have: n, items: Array(n).fill({ title: 'Swim with dolphins' }), earnedWith: n - 1, ...extra });
    expect(storyLabel(ticks('bucketDone', 1))).toBe('The first thing ticked off');
    expect(storyLabel(ticks('bucketDone', 5))).toBe('Your fifth thing ticked off');
    expect(storyLabel(ticks('bucketDone', 25))).toBe('Your 25th thing ticked off');
    expect(storyLabel(ticks('bucketHalf', 5))).toBe('The one that made it half way');
    expect(storyLabel(ticks('bucketAll', 10))).toBe('The last on the list');
    expect(storyLabel(ticks('bucketYear', 1, { year: 2019 }))).toBe('The first thing ticked off in 2019');
  });

  it('has none while nothing has earned it', () => {
    expect(storyLabel({ ...places('countries', ['GB']), need: 5, earnedWith: null })).toBeNull();
  });
});

describe('an item’s words', () => {
  it('names each kind of thing', () => {
    expect(storyItemName({ kind: 'places' }, { code: 'GB' })).toBe('United Kingdom');
    expect(storyItemName({ kind: 'stamps' }, { name: 'Eiffel Tower' })).toBe('Eiffel Tower');
    expect(storyItemName({ kind: 'oneShots' }, { itemKey: 'puffin' })).toBe('Atlantic puffin');
    expect(storyItemName({ kind: 'oneShots' }, { itemKey: 'gone-now' })).toBe('gone-now');
    expect(storyItemName({ kind: 'capitals' }, { key: 'Q90' })).toBe('Paris');
    expect(storyItemName({ kind: 'capitals' }, { key: 'Q1' })).toBe('Q1');
    expect(storyItemName({ kind: 'bucket' }, { itemId: 'b1', title: 'Swim with dolphins' })).toBe('Swim with dolphins');
  });

  it('says when, as precisely as it was given, a traveller’s with the trip', () => {
    expect(storyItemWhen({ kind: 'places' }, { on: '2014-06-12' })).toBe('12 Jun 2014');
    expect(storyItemWhen({ kind: 'places' }, { on: null })).toBe('');
    expect(storyItemWhen({ kind: 'places' }, { on: '2025-03-08', trip: { title: 'Lisbon' } })).toBe('On Lisbon, 8 Mar 2025');
    expect(storyItemWhen({ kind: 'places' }, { on: null, trip: { title: 'Lisbon' } })).toBe('On Lisbon');
    expect(storyItemWhen({ kind: 'oneShots' }, { on: '2013-06-01', datePrecision: 'MONTH' })).toBe('June 2013');
    expect(storyItemWhen({ kind: 'oneShots' }, { on: '2013-01-01', datePrecision: 'YEAR' })).toBe('2013');
    expect(storyItemWhen({ kind: 'oneShots' }, { on: null, datePrecision: null })).toBe('');
    expect(storyItemWhen({ kind: 'capitals' }, { on: '2019-05-04' })).toBe('4 May 2019');
    expect(storyItemWhen({ kind: 'bucket' }, { on: '2019-04-14', datePrecision: 'DAY' })).toBe('14 Apr 2019');
    expect(storyItemWhen({ kind: 'bucket' }, { on: '2024-03-01', datePrecision: 'MONTH' })).toBe('March 2024');
    // A hidden tick's day, kept from a viewer
    expect(storyItemWhen({ kind: 'bucket' }, { on: null, datePrecision: null })).toBe('');
  });

  it('says where a stamp or a sighting was, never a place’s own', () => {
    expect(storyItemWhere({ kind: 'stamps' }, { code: 'FR' })).toBe('France');
    expect(storyItemWhere({ kind: 'oneShots' }, { code: null })).toBe('');
    expect(storyItemWhere({ kind: 'places' }, { code: 'FR' })).toBe('');
    expect(storyItemWhere({ kind: 'capitals' }, { key: 'Q23436', code: 'XC' })).toBe('Scotland');
    expect(storyItemWhere({ kind: 'bucket' }, { code: 'IT' })).toBe('Italy');
    expect(storyItemWhere({ kind: 'bucket' }, { code: null })).toBe('');
  });
});

describe('the rest of the card', () => {
  it('says what put a photo badge’s count there', () => {
    expect(photoHeadline({ need: 100, photo: { video: false, addedOn: '2024-03-03' } })).toBe('Your 100th photo went on the map on 3 Mar 2024.');
    expect(photoHeadline({ need: 100, photo: { video: true, addedOn: '2024-03-03' } })).toBe('Your 100th photo or video went on the map on 3 Mar 2024.');
    expect(photoHeadline({ need: 100, photo: null })).toBeNull();
  });

  it('says when an earned badge has fewer to show than it took', () => {
    expect(storyShortfall({ kind: 'places', need: 10, have: 9, earnedWith: null })).toBe('It was earned with 10; 9 show on the map now.');
    expect(storyShortfall({ kind: 'places', need: 1, have: 0, earnedWith: null })).toBe('It was earned with 1; 0 show on the map now.');
    expect(storyShortfall({ kind: 'photos', need: 1000, have: 1, photo: null })).toBe('It was earned with 1,000; 1 shows on the map now.');
    expect(storyShortfall({ kind: 'places', need: 1, have: 1, earnedWith: 0 })).toBeNull();
    expect(storyShortfall({ kind: 'photos', need: 100, have: 100, photo: {} })).toBeNull();
  });

  it('heads a list of more than one, in the words of its kind', () => {
    expect(storyListHeading(places('countries', ['GB', 'IE']))).toBe('In the order you went');
    expect(storyListHeading(places('countries', ['GB']))).toBeNull();
    expect(storyListHeading({ kind: 'stamps', measure: 'landmarks', items: [{}, {}] })).toBe('In the order stamped');
    expect(storyListHeading({ kind: 'bucket', measure: 'bucketHalf', items: [{}, {}] })).toBe('In the order done');
    expect(storyListHeading({ kind: 'bucket', measure: 'bucketYear', year: 2019, items: [{}, {}] })).toBe('Everything ticked off in 2019');
    expect(storyListHeading({ kind: 'oneShots', measure: 'bigFive', items: [{}, {}] })).toBe('In the order seen');
    expect(storyListHeading({ kind: 'oneShots', measure: 'oneShotsJourneys', items: [{}, {}] })).toBe('In the order done');
    expect(storyListHeading({ kind: 'capitals', measure: 'capitals', items: [{}, {}] })).toBe('In the order ticked');
    expect(storyListHeading({ kind: 'photos', measure: 'photos', items: [] })).toBeNull();
  });

  // 2 Jan 2027, the browser test run's finding 38: a visitor reads the owner's name for "your"
  it('names the owner to a visitor, or the map when there’s no name', () => {
    const ten = places('countries', ['GB', 'IE', 'US', 'NL', 'ES', 'FR', 'PT', 'GR', 'TR', 'MA']);
    expect(storyLabel(ten, { whose: 'Riley' })).toBe('Riley’s tenth country');
    expect(storyLabel(ten, { whose: '' })).toBe('This map’s tenth country');
    // A traveller chosen is named over the owner
    expect(storyLabel(ten, { name: 'Ann', whose: 'Riley' })).toBe('Ann’s tenth country');
    expect(storyLabel(places('place', ['AQ'], { code: 'AQ' }), { whose: 'Riley' })).toBe('Riley made it to');
    expect(storyLabel(places('place', ['AQ'], { code: 'AQ' }), { whose: '' })).toBe('Made it to');
    const photo = { need: 100, photo: { video: false, addedOn: '2024-03-03' } };
    expect(photoHeadline(photo, { whose: 'Riley' })).toBe('Riley’s 100th photo went on the map on 3 Mar 2024.');
    expect(photoHeadline(photo, { whose: '' })).toBe('This map’s 100th photo went on the map on 3 Mar 2024.');
    expect(storyListHeading(places('countries', ['GB', 'IE']), { whose: 'Riley' })).toBe('In the order Riley went');
    expect(storyListHeading(places('countries', ['GB', 'IE']), { whose: '' })).toBe('In the order first visited');
    expect(storyListHeading({ kind: 'stamps', measure: 'landmarks', items: [{}, {}] }, { whose: 'Riley' })).toBe('In the order stamped');
  });
});
