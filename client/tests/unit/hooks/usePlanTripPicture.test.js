import { beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import usePlanTripPicture from '@/hooks/usePlanTripPicture';
import { loadLandmarks } from '@/hooks/useLandmarks';
import { PLAN_TRIP_WORLD } from '@/utils/trips/planTripPicture';

// The place's landmarks as the map's list gives them; the guides', postcards' and photos' lists
// are the real ones
vi.mock('@/hooks/useLandmarks', () => ({ loadLandmarks: vi.fn() }));

const PERU = [
  { slug: 'historic-centre-of-cusco', name: 'Historic Centre of Cusco', wikidataId: 'Q28502997' },
  { slug: 'machu-picchu', name: 'Machu Picchu', wikidataId: 'Q676203' },
];

describe('usePlanTripPicture', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    loadLandmarks.mockResolvedValue({ all: PERU, inPlace: (code) => (code === 'PE' ? PERU : []) });
  });

  // 19 Dec 2026, the user's design: Machu Picchu over "Plan a trip" to Peru
  it('gives a place its best-known landmark’s photo, with its credit', async () => {
    const { result } = renderHook(() => usePlanTripPicture('PE'));
    expect(result.current).toBeNull();
    await waitFor(() => expect(result.current).not.toBeNull(), { timeout: 15000 });
    expect(result.current.key).toBe('machu-picchu');
    expect(result.current.src).toMatch(/postcardPhotos\/machu-picchu-1200\.webp$/);
    expect(result.current.credit).toEqual(expect.objectContaining({ author: 'Draceane', licence: expect.stringMatching(/^CC/) }));
  }, 20000);

  it('gives no place, a place with no photo, or lists that can’t be fetched the world', async () => {
    expect(renderHook(() => usePlanTripPicture(null)).result.current).toBe(PLAN_TRIP_WORLD);

    const nowhere = renderHook(() => usePlanTripPicture('XN'));
    await waitFor(() => expect(nowhere.result.current).toBe(PLAN_TRIP_WORLD), { timeout: 15000 });

    loadLandmarks.mockRejectedValue(new Error('offline'));
    const offline = renderHook(() => usePlanTripPicture('PE'));
    await waitFor(() => expect(offline.result.current).toBe(PLAN_TRIP_WORLD));
  }, 20000);

  // The planner's first stop can change (a stop moved up, or the first taken off)
  it('follows a new place, showing nothing old meanwhile, and the world once there’s none', async () => {
    const { result, rerender } = renderHook(({ code }) => usePlanTripPicture(code), { initialProps: { code: 'XN' } });
    await waitFor(() => expect(result.current).toBe(PLAN_TRIP_WORLD), { timeout: 15000 });
    rerender({ code: 'PE' });
    expect(result.current).toBeNull();
    await waitFor(() => expect(result.current?.key).toBe('machu-picchu'), { timeout: 15000 });
    rerender({ code: null });
    expect(result.current).toBe(PLAN_TRIP_WORLD);
  }, 20000);
});
