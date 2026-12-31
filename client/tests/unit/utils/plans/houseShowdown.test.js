// The travel showdown's advert: its example head to head and the parts it leaves out
// (src/utils/plans/houseShowdown.js)
import { describe, expect, it } from 'vitest';
import { SHOWDOWN_DROPS, showdownBarMin, showdownRows, showdownShows } from '@/utils/plans/houseShowdown';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';
import { VS_CATEGORIES } from '@/utils/vs/vsRules';
import { FILL_LAYOUTS } from '@/utils/plans/houseFit';

describe('showdownRows', () => {
  it('gives each category its medals as the showdown does, and your share of the bar', () => {
    expect(showdownRows([{ category: 'countries', values: [18, 23] }])).toEqual([{ category: 'countries', values: [18, 23], medals: ['silver', 'gold'], share: 44 }]);
    // A tie shares gold; nothing at all, no medals and half the bar each
    expect(showdownRows([{ category: 'flights', values: [3, 3] }])[0]).toMatchObject({ medals: ['gold', 'gold'], share: 50 });
    expect(showdownRows([{ category: 'flights', values: [0, 0] }])[0]).toMatchObject({ medals: [null, null], share: 50 });
  });
});

describe('the card’s example', () => {
  const { showdown } = HOUSE_CARDS.compare;

  it('is you and a friend, never a real person, in the showdown’s own categories, the friend ahead on countries', () => {
    expect(showdown.rivals).toEqual(['You', 'A friend']);
    for (const { category } of showdown.scores) expect(VS_CATEGORIES).toContain(category);
    const [countries] = showdown.scores;
    expect(countries.category).toBe('countries');
    expect(countries.values[1]).toBeGreaterThan(countries.values[0]);
  });

  it('says what it is in three fields', () => {
    expect(showdown.fields.map((field) => field.label)).toEqual(['Friends', 'Medals', 'Your map']);
  });
});

describe('showdownShows', () => {
  it('has a list for every layout, the hook and the button never in one', () => {
    for (const layout of FILL_LAYOUTS) {
      const { words, board } = SHOWDOWN_DROPS[layout];
      for (const part of ['hook', 'cta']) expect([...words, ...board]).not.toContain(part);
    }
  });

  it('leaves out the first `words` of the words’ list and the first `board` of the head to head’s', () => {
    expect(showdownShows('column', 0, 0, 'fields')).toBe(true);
    expect(showdownShows('column', 1, 0, 'fields')).toBe(false);
    expect(showdownShows('column', 1, 0, 'third')).toBe(true);
    expect(showdownShows('row', 3, 0, 'third')).toBe(true);
    expect(showdownShows('row', 0, 1, 'third')).toBe(false);
    expect(showdownShows('row', 0, 1, 'kicker')).toBe(true);
    expect(showdownShows('slim', 2, 0, 'board')).toBe(false);
    expect(showdownShows('slim', 2, 0, 'stamp')).toBe(true);
    // A part no list names always shows
    expect(showdownShows('strip', 9, 9, 'hook')).toBe(true);
  });
});

describe('showdownBarMin', () => {
  it('scales with the box, never under 20', () => {
    expect(showdownBarMin(1)).toBe(36);
    expect(showdownBarMin(0.5)).toBe(20);
  });
});
