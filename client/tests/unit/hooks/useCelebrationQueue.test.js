// Celebrations one after another off the map page (src/hooks/useCelebrationQueue.js; the photo
// scan's new countries, 22 Dec 2026)
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import useCelebrationQueue from '@/hooks/useCelebrationQueue';
import { preloadLandmarks } from '@/hooks/useLandmarks';
import { preloadOutlineDetail } from '@/utils/map/countryOutline';

vi.mock('@/components/map/lazyMapPanels', () => ({ CelebrationDialog: { preload: vi.fn(() => Promise.resolve()) } }));
vi.mock('@/hooks/useLandmarks', () => ({ preloadLandmarks: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/map/countryOutline', () => ({ preloadOutlineDetail: vi.fn(() => Promise.resolve()) }));

const country = (code) => ({ kind: 'country', code, status: 'VISITED', firstVisitedOn: null });

beforeEach(() => vi.clearAllMocks());

describe('useCelebrationQueue', () => {
  it('shows each in turn once what it draws is in, counting the ones waiting', async () => {
    const { result } = renderHook(() => useCelebrationQueue());
    expect(result.current.current).toBeNull();
    act(() => result.current.celebrate([country('IT'), country('JP')]));
    await waitFor(() => expect(result.current.current).toEqual(country('IT')));
    expect(result.current.waiting).toBe(1);
    expect(preloadLandmarks).toHaveBeenCalled();
    expect(preloadOutlineDetail.mock.calls.map(([code]) => code)).toEqual(['IT', 'JP']);
    const firstId = result.current.id;
    act(() => result.current.close());
    expect(result.current.current).toEqual(country('JP'));
    expect(result.current.id).not.toBe(firstId);
    expect(result.current.waiting).toBe(0);
    act(() => result.current.close());
    expect(result.current.current).toBeNull();
  });

  it('skips the rest at once', async () => {
    const { result } = renderHook(() => useCelebrationQueue());
    act(() => result.current.celebrate([country('IT'), country('JP'), country('PE')]));
    await waitFor(() => expect(result.current.waiting).toBe(2));
    act(() => result.current.skipRest());
    expect(result.current.current).toBeNull();
  });

  it('shows none when they aren’t wanted, or there’s nothing to show', async () => {
    const off = renderHook(() => useCelebrationQueue({ wanted: false }));
    act(() => off.result.current.celebrate([country('IT')]));
    const none = renderHook(() => useCelebrationQueue());
    act(() => none.result.current.celebrate([]));
    await new Promise((resolve) => setTimeout(resolve, 20));
    expect(off.result.current.current).toBeNull();
    expect(none.result.current.current).toBeNull();
    expect(preloadLandmarks).not.toHaveBeenCalled();
  });
});
