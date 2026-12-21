import { beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import useMapTripList, { preloadMapTripList } from '@/hooks/useMapTripList';
import { getMapTrips } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';

vi.mock('@/api/travelApi', () => ({ getMapTrips: vi.fn() }));

const TRIPS = [{ id: 't1', title: 'Italian summer' }];
const MAP = { id: 'm1', name: 'Charlie & Alex' };

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
});

describe('useMapTripList', () => {
  // With the map's name, for the map's trips page (21 Dec 2026)
  it('fetches the map’s trips and its name', async () => {
    getMapTrips.mockResolvedValue({ trips: TRIPS, map: MAP });
    const { result } = renderHook(() => useMapTripList('m1'));
    expect(result.current).toEqual({ trips: null, map: null, error: null });
    await waitFor(() => expect(result.current.trips).toEqual(TRIPS));
    expect(result.current.map).toEqual(MAP);
    expect(getMapTrips).toHaveBeenCalledWith('m1');
  });

  it('shows the copy kept from the page’s preload at once, and asks again quietly', async () => {
    getMapTrips.mockResolvedValue({ trips: TRIPS, map: MAP });
    preloadMapTripList('m1');
    await waitFor(() => expect(getMapTrips).toHaveBeenCalledTimes(1));
    await Promise.resolve();
    const newer = [...TRIPS, { id: 't2', title: 'Japan' }];
    getMapTrips.mockResolvedValue({ trips: newer });
    const { result } = renderHook(() => useMapTripList('m1'));
    expect(result.current.trips).toEqual(TRIPS);
    expect(result.current.map).toEqual(MAP);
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
