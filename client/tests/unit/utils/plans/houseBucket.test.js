// How the bucket list's advert fills its box (31 Dec 2026): src/utils/plans/houseBucket.js
import { describe, expect, it } from 'vitest';
import { BUCKET_DROPS, BUCKET_LIST_OVER, bucketListMinWidth, bucketListRows, bucketListShrink, bucketPostmarkWidth, bucketShows } from '@/utils/plans/houseBucket';
import { FILL_LAYOUTS } from '@/utils/plans/houseFit';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';
import { BUCKET_PHOTOS_MAX } from '@/utils/bucketList/bucketRules';

describe('houseBucket', () => {
  it('has the parts each layout leaves out, never the hook or the button, and keeps the list for fewer than all of them', () => {
    for (const layout of FILL_LAYOUTS) {
      expect(BUCKET_DROPS[layout]).not.toContain('hook');
      expect(BUCKET_DROPS[layout]).not.toContain('cta');
      expect(BUCKET_LIST_OVER[layout]).toBeLessThan(BUCKET_DROPS[layout].length);
      // The line of what it is goes last, never for the list
      expect(BUCKET_DROPS[layout].at(-1)).toBe('info');
    }
  });

  it('shows a part until its turn to go', () => {
    expect(bucketShows('column', 0, 'postmark')).toBe(true);
    expect(bucketShows('column', 1, 'postmark')).toBe(false);
    expect(bucketShows('column', 1, 'points')).toBe(true);
    expect(bucketShows('column', 4, 'info')).toBe(false);
    expect(bucketShows('slim', 1, 'stamp')).toBe(false);
    // What a layout never leaves out always shows
    expect(bucketShows('strip', 9, 'hook')).toBe(true);
  });

  it('takes a row off down to two, then the parts it may spare, then the last row but one, then the list', () => {
    expect(bucketListShrink('column', 3, 0)).toBe('row');
    expect(bucketListShrink('column', 2, 0)).toBe('part');
    expect(bucketListShrink('column', 2, BUCKET_LIST_OVER.column)).toBe('row');
    expect(bucketListShrink('column', 1, BUCKET_LIST_OVER.column)).toBe('list');
    expect(bucketListShrink('strip', 2, 1)).toBe('row');
    expect(bucketListShrink('strip', 1, 1)).toBe('list');
  });

  it('draws four rows in a row\'s wide list, three elsewhere, and no list narrower than reads', () => {
    expect(bucketListRows('row')).toBe(4);
    expect(bucketListRows('column')).toBe(3);
    expect(bucketListRows('strip')).toBe(3);
    expect(bucketListMinWidth(0.62)).toBe(180);
    expect(bucketListMinWidth(1)).toBe(260);
  });

  it('puts the postmark in a column from 400 wide and over a row\'s list, never in a strip or a list item', () => {
    expect(bucketPostmarkWidth('column', 360, 0.64)).toBe(0);
    expect(bucketPostmarkWidth('column', 560, 1)).toBe(157);
    expect(bucketPostmarkWidth('row', 980, 1)).toBe(196);
    expect(bucketPostmarkWidth('strip', 860, 1)).toBe(0);
    expect(bucketPostmarkWidth('slim', 1198, 1)).toBe(0);
  });

  it('has the card\'s sample list (the page\'s own sample, a done one first) and its points, true to the list\'s rules', () => {
    const { items, points } = HOUSE_CARDS.bucketList.bucket;
    expect(items.length).toBeGreaterThanOrEqual(4);
    expect(items[0].done).toBe(true);
    expect(items.slice(1).every((item) => !item.done && item.place)).toBe(true);
    expect(points[0]).toContain(`${BUCKET_PHOTOS_MAX} photos`);
    // The navy banner's words stay its own
    expect(HOUSE_CARDS.bucketList.points).toBeUndefined();
  });
});
