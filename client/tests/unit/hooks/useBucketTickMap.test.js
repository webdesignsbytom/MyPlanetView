// What ticking a thing off needs of its map, on the bucket list's own page
// (src/hooks/useBucketTickMap.js; 20 Dec 2026, the user's wish)
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import useBucketTickMap from '@/hooks/useBucketTickMap';
import { getMap, getMapTrips } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ getMap: vi.fn(), getMapTrips: vi.fn() }));

beforeEach(() => {
  vi.clearAllMocks();
  getMap.mockResolvedValue({ map: { id: 'm1', visits: [] } });
  getMapTrips.mockResolvedValue({ trips: [{ id: 't1' }] });
});

describe('useBucketTickMap', () => {
  it('reads the map’s details and trips together', async () => {
    const { result } = renderHook(() => useBucketTickMap('m1'));
    await waitFor(() => expect(result.current.map).toEqual({ id: 'm1', visits: [] }));
    expect(result.current.trips).toEqual([{ id: 't1' }]);
    expect(result.current.error).toBeNull();
    expect(getMap).toHaveBeenCalledWith('m1');
    expect(getMapTrips).toHaveBeenCalledWith('m1');
  });

  it('reads nothing while not wanted', () => {
    const { result } = renderHook(() => useBucketTickMap('m1', { enabled: false }));
    expect(result.current.map).toBeNull();
    expect(getMap).not.toHaveBeenCalled();
  });

  it('reads them again on reload, keeping what it has if that fails', async () => {
    const { result } = renderHook(() => useBucketTickMap('m1'));
    await waitFor(() => expect(result.current.map).not.toBeNull());
    getMap.mockRejectedValueOnce(Object.assign(new Error('offline'), { friendlyMessage: 'No response.' }));
    act(() => result.current.reload());
    await waitFor(() => expect(getMap).toHaveBeenCalledTimes(2));
    expect(result.current.map).toEqual({ id: 'm1', visits: [] });
    expect(result.current.error).toBeNull();
  });

  it('says what went wrong when there’s nothing to show', async () => {
    getMap.mockRejectedValue(Object.assign(new Error('offline'), { friendlyMessage: 'No response.' }));
    const { result } = renderHook(() => useBucketTickMap('m1'));
    await waitFor(() => expect(result.current.error).toBe('No response.'));
    expect(result.current.map).toBeNull();
  });

  it('never shows another map’s details once the page moves on', async () => {
    const { result, rerender } = renderHook(({ id }) => useBucketTickMap(id), { initialProps: { id: 'm1' } });
    await waitFor(() => expect(result.current.map).not.toBeNull());
    getMap.mockReturnValue(new Promise(() => {}));
    rerender({ id: 'm2' });
    expect(result.current.map).toBeNull();
  });
});
