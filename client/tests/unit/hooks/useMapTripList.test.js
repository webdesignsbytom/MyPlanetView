import { beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import useMapTripList, { preloadMapTripList } from '@/hooks/useMapTripList';
import { getMapTrips } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';

vi.mock('@/api/travelApi', () => ({ getMapTrips: vi.fn() }));

const TRIPS = [{ id: 't1', title: 'Italian summer' }];

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
});

describe('useMapTripList', () => {
  it('fetches the map’s trips', async () => {
    getMapTrips.mockResolvedValue({ trips: TRIPS });
    const { result } = renderHook(() => useMapTripList('m1'));
    expect(result.current).toEqual({ trips: null, error: null });
    await waitFor(() => expect(result.current.trips).toEqual(TRIPS));
    expect(getMapTrips).toHaveBeenCalledWith('m1');
  });

  it('shows the copy kept from the page’s preload at once, and asks again quietly', async () => {
    getMapTrips.mockResolvedValue({ trips: TRIPS });
    preloadMapTripList('m1');
    await waitFor(() => expect(getMapTrips).toHaveBeenCalledTimes(1));
    await Promise.resolve();
    const newer = [...TRIPS, { id: 't2', title: 'Japan' }];
    getMapTrips.mockResolvedValue({ trips: newer });
    const { result } = renderHook(() => useMapTripList('m1'));
    expect(result.current.trips).toEqual(TRIPS);
    await waitFor(() => expect(result.current.trips).toEqual(newer));
  });

  it('says it failed only with nothing to show', async () => {
    getMapTrips.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    const { result } = renderHook(() => useMapTripList('m1'));
    await waitFor(() => expect(result.current.error).toBe('Offline.'));
    expect(result.current.trips).toBeNull();
  });

  it('asks for nothing when it isn’t wanted', () => {
    renderHook(() => useMapTripList('m1', { enabled: false }));
    renderHook(() => useMapTripList(null));
    preloadMapTripList(null);
    expect(getMapTrips).not.toHaveBeenCalled();
  });
});
