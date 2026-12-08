// The community counts' rule (src/utils/communityCounts.js; docs/API.md "Community counts")
import { describe, expect, it } from 'vitest';
import { COMMUNITY_COUNT_MIN, COMMUNITY_KEPT_MINUTES, shownCount } from '../src/utils/communityCounts.js';

describe('shownCount', () => {
  it('shows a count from the minimum up, and nothing below it', () => {
    expect(COMMUNITY_COUNT_MIN).toBe(1000);
    expect(shownCount(0)).toBeNull();
    expect(shownCount(999)).toBeNull();
    expect(shownCount(1000)).toBe(1000);
    expect(shownCount(48210)).toBe(48210);
  });

  it('shows nothing that isn’t a whole count', () => {
    for (const value of [null, undefined, '5000', 1000.5, Number.NaN, -1]) expect(shownCount(value)).toBeNull();
  });

  it('is kept an hour', () => {
    expect(COMMUNITY_KEPT_MINUTES).toBe(60);
  });
});
