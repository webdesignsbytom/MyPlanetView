import { describe, expect, it } from 'vitest';
import { GUIDE_ARRANGEMENT_COUNTS, guideStampPlaces } from '@/utils/countries/guideStampPlaces';

// 23 Dec 2026, the user's wish: the daily landmark's mix of stamps on every page's prints, with no
// pattern from page to page, each page different but fixed
describe('guideStampPlaces', () => {
  it('gives a guide the same arrangement every time', () => {
    expect(guideStampPlaces('FR', true)).toBe(guideStampPlaces('FR', true));
    expect(guideStampPlaces('FR', false)).toBe(guideStampPlaces('FR', false));
  });

  it('gives guides side by side different arrangements, each used', () => {
    // Cambodia keeps the first (the postmark above the photo), Japan and Germany the others
    expect(guideStampPlaces('KH', true).postmark.place).toContain('left-[18%]');
    const picks = ['KH', 'JP', 'DE'].map((code) => guideStampPlaces(code, true));
    expect(new Set(picks).size).toBe(GUIDE_ARRANGEMENT_COUNTS.withPhoto);
    expect(new Set(['FR', 'GB'].map((code) => guideStampPlaces(code, false))).size).toBe(GUIDE_ARRANGEMENT_COUNTS.posterOnly);
  });

  it('names a postmark and two city stamps in each, no two inks alike', () => {
    for (const code of ['KH', 'JP', 'DE', 'FR', 'GB']) {
      for (const withPhoto of [true, false]) {
        const { postmark, stamps } = guideStampPlaces(code, withPhoto);
        expect(postmark.ink).toMatch(/^postmark-(blue|green|brown)$/);
        expect(['left', 'right']).toContain(postmark.waves);
        expect(stamps).toHaveLength(2);
        expect(new Set(stamps.map((stamp) => stamp.ink)).size).toBe(2);
        for (const stamp of stamps) expect(stamp.place).toMatch(/w-\[\d+%\]/);
      }
    }
  });
});
