// @vitest-environment node
// A share card's close-up drawn with its small places' detailed outlines
// (src/utils/shareCard/cropDetail.js; 17 Dec 2026, the user's report: a small place drawn big
// from the whole map's outlines is a jagged polygon, as Bali was in the celebration).
import { describe, expect, it } from 'vitest';
import { CROP_DETAIL_SPAN, cropDetailCodes, loadCropDetail } from '@/utils/shareCard/cropDetail';
import { cropAround } from '@/utils/shareCard/cardMapView';
import IRELAND from '@/utils/map/detailShapes/IE.js';

// The British Isles close up, as a card of the UK and Ireland crops it
const BRITISH_ISLES = cropAround(['GB', 'IE']).view;

describe('cropDetailCodes', () => {
  it('is the small places with land in the crop, never a big country (the user: “big countries dont need a complex outline”)', () => {
    const codes = cropDetailCodes(BRITISH_ISLES);
    expect(codes).toEqual(expect.arrayContaining(['GB', 'IE', 'FO']));
    // France is in the crop's corner, but big
    expect(codes).not.toContain('FR');
  });

  it('is the UK’s four nations on a map that splits it, else the UK', () => {
    expect(cropDetailCodes(BRITISH_ISLES)).not.toContain('XE');
    const split = cropDetailCodes(BRITISH_ISLES, { splitUk: true });
    expect(split).toEqual(expect.arrayContaining(['XE', 'XC', 'XW', 'XI', 'IE']));
    expect(split).not.toContain('GB');
  });

  it('is nothing for a crop wider than CROP_DETAIL_SPAN, nor the whole world', () => {
    expect(CROP_DETAIL_SPAN).toBe(320);
    expect(cropDetailCodes([900, 100, CROP_DETAIL_SPAN + 1, 200])).toEqual([]);
    expect(cropDetailCodes(null)).toEqual([]);
  });
});

describe('loadCropDetail', () => {
  it('fetches each one’s detailed outline: `{ code: paths }`', async () => {
    const detail = await loadCropDetail(BRITISH_ISLES);
    expect(detail.IE).toEqual(IRELAND);
    expect(Object.keys(detail).sort()).toEqual(cropDetailCodes(BRITISH_ISLES).sort());
  });
});
