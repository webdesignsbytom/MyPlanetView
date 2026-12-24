// A sight's photos on its map (src/hooks/useScrapbookPhotos.js; 15 Dec 2026, the scrapbook page).
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import useScrapbookPhotos from '@/hooks/useScrapbookPhotos';
import { getPhotoPage } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';

vi.mock('@/api/travelApi', () => ({ getPhotoPage: vi.fn() }));

const photo = (id) => ({ id, thumbUrl: `https://example.test/${id}.jpg` });

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
});

describe('useScrapbookPhotos', () => {
  it('asks for nothing while not enabled', () => {
    const { result } = renderHook(() => useScrapbookPhotos('map-1', 'lm-1', { enabled: false }));
    expect(getPhotoPage).not.toHaveBeenCalled();
    expect(result.current.photos).toEqual([]);
    expect(result.current.loading).toBe(false);
  });

  it('fetches the landmark’s photos on the map with their screen-sized copies', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo('p1')], nextCursor: null });
    const { result } = renderHook(() => useScrapbookPhotos('map-1', 'lm-1'));
    expect(result.current.loading).toBe(true);
    await waitFor(() => expect(result.current.photos).toEqual([photo('p1')]));
    expect(getPhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', landmark: 'lm-1', limit: 30, display: true });
    expect(result.current.loading).toBe(false);
  });

  it('adds the next page, kept for next time', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: 'c2' }).mockResolvedValueOnce({ photos: [photo('p2')], nextCursor: null });
    const { result, unmount } = renderHook(() => useScrapbookPhotos('map-1', 'lm-1'));
    await waitFor(() => expect(result.current.nextCursor).toBe('c2'));
    await act(() => result.current.loadMore());
    expect(getPhotoPage).toHaveBeenLastCalledWith({ mapId: 'map-1', landmark: 'lm-1', limit: 30, display: true, cursor: 'c2' });
    expect(result.current.photos.map((p) => p.id)).toEqual(['p1', 'p2']);
    expect(result.current.nextCursor).toBeNull();
    unmount();
    const again = renderHook(() => useScrapbookPhotos('map-1', 'lm-1'));
    expect(again.result.current.photos.map((p) => p.id)).toEqual(['p1', 'p2']);
    expect(getPhotoPage).toHaveBeenCalledTimes(2);
  });

  it('says why when they can’t be loaded', async () => {
    getPhotoPage.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No response from the server.' }));
    const { result } = renderHook(() => useScrapbookPhotos('map-1', 'lm-1'));
    await waitFor(() => expect(result.current.error).toBe('No response from the server.'));
    expect(result.current.photos).toEqual([]);
  });
});
