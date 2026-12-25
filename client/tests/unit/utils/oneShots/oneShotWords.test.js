// @vitest-environment node
// Life's One Shots' words: the lists, their groups, progress and a tick's when and where.
import { describe, expect, it } from 'vitest';
import {
  ONE_SHOT_LIST_LABELS,
  ONE_SHOT_NOT_YET_WORDS,
  listChoiceWords,
  oneShotGroupLabel,
  oneShotGroups,
  oneShotProgress,
  oneShotsInPlace,
  progressWords,
  seenWords,
  tickedWords,
} from '@/utils/oneShots/oneShotWords';

describe('the lists and groups', () => {
  it('name the lists and each group, the journeys’ water apart from the wonders’', () => {
    expect(ONE_SHOT_LIST_LABELS).toEqual({ WILDLIFE: 'Wildlife', WONDERS: 'Nature’s wonders', JOURNEYS: 'Journeys and feats' });
    expect(oneShotGroupLabel('WONDERS', 'water')).toBe('Water and ice');
    expect(oneShotGroupLabel('JOURNEYS', 'water')).toBe('On the water');
    expect(oneShotGroupLabel('WONDERS', 'volcanoes')).toBe('Volcanoes');
  });

  // 18 Dec 2026, the user's wish: "not ticked yet should say not yet seen"
  it('say one not ticked is not yet seen, a journey not yet done', () => {
    expect(ONE_SHOT_NOT_YET_WORDS).toEqual({ WILDLIFE: 'Not yet seen', WONDERS: 'Not yet seen', JOURNEYS: 'Not yet done' });
  });

  it('give a list’s items in their groups, in order', () => {
    const groups = oneShotGroups('WONDERS');
    expect(groups.map((g) => g.group)).toEqual(['sky', 'volcanoes', 'water', 'land']);
    expect(groups[1].items.map((item) => item.key)).toContain('erupting-volcano');
  });
});

describe('progress', () => {
  it('counts each list from the ticks, in words', () => {
    const progress = oneShotProgress([{ itemKey: 'lion' }, { itemKey: 'northern-lights' }, { itemKey: 'lion' }]);
    expect(progress.WILDLIFE).toEqual({ have: 1, total: 105 });
    expect(progress.JOURNEYS).toEqual({ have: 0, total: 43 });
    expect(progressWords('WILDLIFE', progress.WILDLIFE)).toBe('1 of 105 animals');
    expect(progressWords('JOURNEYS', progress.JOURNEYS)).toBe('0 of 43 journeys and feats');
  });
});

describe('listChoiceWords', () => {
  // The list picker's choices (17 Dec 2026, the user's redesign: "Wildlife 28/80")
  it('names a list and how many of it are ticked', () => {
    expect(listChoiceWords('WILDLIFE', { have: 28, total: 80 })).toBe('Wildlife 28/80');
    expect(listChoiceWords('WONDERS', { have: 0, total: 32 })).toBe('Nature’s wonders 0/32');
    expect(listChoiceWords('JOURNEYS', { have: 17, total: 43 })).toBe('Journeys and feats 17/43');
  });
});

describe('seenWords', () => {
  it('says when and where, as much as is known', () => {
    expect(seenWords({ seenOn: '2024-03-01', datePrecision: 'MONTH', countryCode: 'KE' })).toBe('March 2024, in Kenya');
    expect(seenWords({ seenOn: null, countryCode: 'KE' })).toBe('In Kenya');
    expect(seenWords({ seenOn: '2019', datePrecision: 'YEAR' })).toBe('2019');
    expect(seenWords({})).toBe('');
    expect(seenWords(null)).toBe('');
  });

  // 9 Dec 2026, the user's wish: a card says only the year
  it('gives only the year when asked, whatever the date’s precision', () => {
    expect(seenWords({ seenOn: '2026-12-16', datePrecision: 'DAY', countryCode: 'ZM' }, { yearOnly: true })).toBe('2026, in Zambia');
    expect(seenWords({ seenOn: '2024-03-01', datePrecision: 'MONTH' }, { yearOnly: true })).toBe('2024');
    expect(seenWords({ seenOn: '2019', datePrecision: 'YEAR', countryCode: 'UG' }, { yearOnly: true })).toBe('2019, in Uganda');
    expect(seenWords({ seenOn: null, countryCode: 'KE' }, { yearOnly: true })).toBe('In Kenya');
  });

  // 17 Dec 2026, the user's redesign: "2016, Kenya" in gold under a card's name
  it('gives the year and place alone, short, for a card', () => {
    expect(seenWords({ seenOn: '2016-08-03', datePrecision: 'DAY', countryCode: 'KE' }, { short: true })).toBe('2016, Kenya');
    expect(seenWords({ seenOn: '2016-08', datePrecision: 'MONTH' }, { short: true })).toBe('2016');
    expect(seenWords({ seenOn: null, countryCode: 'TZ' }, { short: true })).toBe('Tanzania');
    expect(seenWords({}, { short: true })).toBe('');
    expect(seenWords(null, { short: true })).toBe('');
  });
});

describe('oneShotsInPlace', () => {
  it('lists what was seen there, and what’s usually seen there still to see', () => {
    const { seen, toSee } = oneShotsInPlace('IS', [{ itemKey: 'puffin', countryCode: 'IS' }]);
    expect(seen.map((s) => s.item.key)).toEqual(['puffin']);
    expect(toSee.map((item) => item.key)).toEqual(expect.arrayContaining(['northern-lights', 'geyser', 'silfra']));
    expect(toSee.map((item) => item.key)).not.toContain('puffin');
  });

  it('leaves out an item seen somewhere else: it isn’t seen here, nor still to see', () => {
    const { seen, toSee } = oneShotsInPlace('IS', [
      { itemKey: 'puffin', countryCode: 'IE' },
      { itemKey: 'northern-lights', countryCode: null },
    ]);
    expect(seen).toEqual([]);
    expect(toSee.map((item) => item.key)).not.toContain('puffin');
    expect(toSee.map((item) => item.key)).not.toContain('northern-lights');
  });

  it('reads a UK nation as the UK, and lists a tick there the catalogue doesn’t place there', () => {
    const { seen, toSee } = oneShotsInPlace('XC', [{ itemKey: 'orca', countryCode: 'XC' }]);
    expect(toSee.map((item) => item.key)).toContain('puffin');
    expect(seen.map((s) => s.item.key)).toEqual(['orca']);
  });

  it('has nothing for a place with no items', () => {
    expect(oneShotsInPlace('LU', [])).toEqual({ seen: [], toSee: [] });
  });
});

// 20 Dec 2026, the user's wish: the celebration's card "doesnt look great"; it says when and where
describe('tickedWords', () => {
  it('says when and where it was seen or done, as much as is known, else that it was ticked', () => {
    expect(tickedWords('WILDLIFE', { seenOn: '2023-08-01', datePrecision: 'MONTH', countryCode: 'KE' })).toBe('Seen August 2023, in Kenya.');
    expect(tickedWords('WONDERS', { seenOn: null, countryCode: 'IS' })).toBe('Seen in Iceland.');
    expect(tickedWords('JOURNEYS', { seenOn: '2019', datePrecision: 'YEAR' })).toBe('Done 2019.');
    expect(tickedWords('JOURNEYS', { seenOn: null, countryCode: 'PE' })).toBe('Done in Peru.');
    expect(tickedWords('WILDLIFE', {})).toBe('Ticked in Life’s One Shots.');
    expect(tickedWords(undefined, null)).toBe('Ticked in Life’s One Shots.');
  });
});
