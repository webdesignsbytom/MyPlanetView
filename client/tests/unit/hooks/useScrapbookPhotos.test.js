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
    expect(result.current.loaded).toBe(false);
  });

  // `loaded`: the list has come, so none means it has none (24 Dec 2026, a country's own page)
  it('says the list has come only once it has, none included', async () => {
    getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
    const { result } = renderHook(() => useScrapbookPhotos('map-1', 'lm-1'));
    expect(result.current.loaded).toBe(false);
    expect(result.current.loading).toBe(true);
    await waitFor(() => expect(result.current.loaded).toBe(true));
    expect(result.current.photos).toEqual([]);
    expect(result.current.loading).toBe(false);
  });

  it('isn’t loaded while not enabled', () => {
    const { result } = renderHook(() => useScrapbookPhotos('map-1', 'lm-1', { enabled: false }));
    expect(result.current.loaded).toBe(false);
  });

  it('is loaded at once from the visit’s cache', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo('p1')], nextCursor: null });
    const first = renderHook(() => useScrapbookPhotos('map-1', 'lm-1'));
    await waitFor(() => expect(first.result.current.loaded).toBe(true));
    first.unmount();
    // Even before it's enabled again
    const again = renderHook(() => useScrapbookPhotos('map-1', 'lm-1', { enabled: false }));
    expect(again.result.current.loaded).toBe(true);
    expect(again.result.current.photos).toEqual([photo('p1')]);
    expect(getPhotoPage).toHaveBeenCalledTimes(1);
  });
});

// A country's own page: the map's photos of the country (24 Dec 2026; docs/API.md "Photos", `country`)
describe('useScrapbookPhotos for a country', () => {
  it('asks for the map’s photos of the country, not a landmark’s', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo('p1')], nextCursor: null });
    const { result } = renderHook(() => useScrapbookPhotos('map-1', null, { country: 'FR' }));
    expect(result.current.loaded).toBe(false);
    await waitFor(() => expect(result.current.loaded).toBe(true));
    expect(getPhotoPage).toHaveBeenCalledTimes(1);
    expect(getPhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', country: 'FR', limit: 30, display: true });
    expect(getPhotoPage.mock.calls[0][0]).not.toHaveProperty('landmark');
    expect(result.current.photos).toEqual([photo('p1')]);
  });

  it('asks for nothing while not enabled, or with neither a landmark nor a country', () => {
    const off = renderHook(() => useScrapbookPhotos('map-1', null, { country: 'FR', enabled: false }));
    const neither = renderHook(() => useScrapbookPhotos('map-1', null));
    expect(getPhotoPage).not.toHaveBeenCalled();
    expect(off.result.current.loaded).toBe(false);
    expect(neither.result.current.loaded).toBe(false);
    expect(neither.result.current.loading).toBe(false);
  });

  it('asks for the landmark’s when given both', async () => {
    getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
    const { result } = renderHook(() => useScrapbookPhotos('map-1', 'lm-1', { country: 'FR' }));
    await waitFor(() => expect(result.current.loaded).toBe(true));
    expect(getPhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', landmark: 'lm-1', limit: 30, display: true });
  });

  it('keeps a country’s photos apart from a landmark’s, and each for the visit', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('fr')], nextCursor: null }).mockResolvedValueOnce({ photos: [photo('lm')], nextCursor: null });
    const country = renderHook(() => useScrapbookPhotos('map-1', null, { country: 'FR' }));
    await waitFor(() => expect(country.result.current.photos).toEqual([photo('fr')]));
    // A landmark whose id looks like the country's key still gets its own
    const landmark = renderHook(() => useScrapbookPhotos('map-1', 'FR'));
    await waitFor(() => expect(landmark.result.current.photos).toEqual([photo('lm')]));
    expect(getPhotoPage).toHaveBeenCalledTimes(2);
    country.unmount();
    landmark.unmount();

    const again = renderHook(() => useScrapbookPhotos('map-1', null, { country: 'FR' }));
    expect(again.result.current.photos).toEqual([photo('fr')]);
    expect(again.result.current.loaded).toBe(true);
    expect(getPhotoPage).toHaveBeenCalledTimes(2);
  });

  it('adds the country’s next page', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: 'c2' }).mockResolvedValueOnce({ photos: [photo('p2')], nextCursor: null });
    const { result } = renderHook(() => useScrapbookPhotos('map-1', null, { country: 'FR' }));
    await waitFor(() => expect(result.current.nextCursor).toBe('c2'));
    await act(() => result.current.loadMore());
    expect(getPhotoPage).toHaveBeenLastCalledWith({ mapId: 'map-1', country: 'FR', limit: 30, display: true, cursor: 'c2' });
    expect(result.current.photos.map((p) => p.id)).toEqual(['p1', 'p2']);
    expect(result.current.loaded).toBe(true);
  });
});
