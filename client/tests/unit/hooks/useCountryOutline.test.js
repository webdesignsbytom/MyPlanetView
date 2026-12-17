// A place's outline on its own, for drawing (src/hooks/useCountryOutline.js): a small place's
// from its detailed outline (17 Dec 2026, the user's report: Bali in the celebration was a
// jagged polygon of 9 points), a big one's the usual (the user: "big countries dont need a
// complex outline").
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';

const points = (paths) => paths.join(' ').match(/-?\d+(?:\.\d+)?/g).length / 2;

// The outlines fetched are kept for the visit (module variables): fresh modules each test
let useCountryOutline;
let detail;
beforeEach(async () => {
  vi.resetModules();
  ({ default: useCountryOutline } = await import('@/hooks/useCountryOutline'));
  detail = await import('@/utils/map/detailedOutlines');
});

describe('useCountryOutline', () => {
  it('draws a small place’s usual outline, then its detailed one once fetched', async () => {
    const { result } = renderHook(() => useCountryOutline('XB'));
    expect(result.current.detailed).toBeUndefined();
    expect(points(result.current.paths)).toBe(9);
    await waitFor(() => expect(result.current.detailed).toBe(true));
    expect(points(result.current.paths)).toBeGreaterThan(30);
  });

  it('draws the detailed outline at once when it’s been fetched already (the celebration waits for it)', async () => {
    await detail.loadDetailedOutline('CY');
    const { result } = renderHook(() => useCountryOutline('CY'));
    expect(result.current.detailed).toBe(true);
  });

  it('keeps a big country’s usual outline and fetches nothing', async () => {
    const { result } = renderHook(() => useCountryOutline('FR'));
    expect(result.current.wantsDetail).toBe(false);
    // A tick for any fetch to land
    await new Promise((resolve) => setTimeout(resolve, 50));
    expect(result.current.detailed).toBeUndefined();
    expect(detail.keptDetailedOutline('FR')).toBeNull();
  });

  it('follows a change of place', async () => {
    const { result, rerender } = renderHook(({ code }) => useCountryOutline(code), { initialProps: { code: 'XB' } });
    await waitFor(() => expect(result.current.detailed).toBe(true));
    const bali = result.current.paths;
    rerender({ code: 'JM' });
    expect(result.current.paths).not.toEqual(bali);
    await waitFor(() => expect(result.current.detailed).toBe(true));
    // Jamaica's own detailed paths
    expect(result.current.paths.every((d) => detail.keptDetailedOutline('JM').includes(d))).toBe(true);
  });

  it('is nothing for a place with no shape', () => {
    const { result } = renderHook(() => useCountryOutline('MC'));
    expect(result.current).toBeNull();
  });
});
