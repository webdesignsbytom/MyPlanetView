// @vitest-environment node
// The detailed outlines, fetched and kept for the visit (src/utils/map/detailedOutlines.js),
// shared by the world map zoomed in (useDetailedShapes) and a small place's outline on its own
// (countryOutline.js; 17 Dec 2026, the user's report: Bali in the celebration was a jagged
// polygon).
import { beforeEach, describe, expect, it, vi } from 'vitest';
import BALI_DETAIL from '@/utils/map/detailShapes/XB.js';

// Kept for the visit (module variables): a fresh module each test
let outlines;
beforeEach(async () => {
  vi.resetModules();
  outlines = await import('@/utils/map/detailedOutlines');
});

describe('detailedOutlines', () => {
  it('fetches a place’s detailed outline and keeps it', async () => {
    expect(outlines.hasDetailedOutline('XB')).toBe(true);
    expect(outlines.keptDetailedOutline('XB')).toBeNull();
    const paths = await outlines.loadDetailedOutline('XB');
    expect(paths).toEqual(BALI_DETAIL);
    expect(outlines.keptDetailedOutline('XB')).toBe(paths);
    // Asked again: the same paths, at once
    await expect(outlines.loadDetailedOutline('XB')).resolves.toBe(paths);
  });

  it('shares one fetch between two asks at once', async () => {
    const [a, b] = await Promise.all([outlines.loadDetailedOutline('CY'), outlines.loadDetailedOutline('CY')]);
    expect(a).toBe(b);
  });

  it('is nothing for a place with no detailed outline (a micro-state’s dot, a pole)', async () => {
    expect(outlines.hasDetailedOutline('MC')).toBe(false);
    await expect(outlines.loadDetailedOutline('MC')).resolves.toBeNull();
    await expect(outlines.loadDetailedOutline('XN')).resolves.toBeNull();
    expect(outlines.keptDetailedOutline('MC')).toBeNull();
  });
});
