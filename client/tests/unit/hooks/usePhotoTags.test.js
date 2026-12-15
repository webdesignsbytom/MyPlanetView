// usePhotoTags: a map's photo tags with how many photos have each (docs/API.md "Photo tags and
// search"), kept for the visit in the panel cache
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import usePhotoTags, { preloadPhotoTags } from '@/hooks/usePhotoTags';
import { getPhotoTags } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';

vi.mock('@/api/travelApi', () => ({ getPhotoTags: vi.fn() }));

const TAGS = [
  { tag: 'sunset', count: 3 },
  { tag: 'Food', count: 1 },
];

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
  getPhotoTags.mockResolvedValue({ tags: TAGS });
});

describe('usePhotoTags', () => {
  it('loads a map’s tags, or a share link’s', async () => {
    const { result } = renderHook(() => usePhotoTags({ mapId: 'm1' }));
    expect(result.current.loading).toBe(true);
    await waitFor(() => expect(result.current.tags).toEqual(TAGS));
    expect(result.current.loading).toBe(false);
    expect(getPhotoTags).toHaveBeenCalledWith({ mapId: 'm1', shareCode: null });
    const shared = renderHook(() => usePhotoTags({ shareCode: 'ABC' }));
    await waitFor(() => expect(shared.result.current.tags).toEqual(TAGS));
    expect(getPhotoTags).toHaveBeenLastCalledWith({ mapId: null, shareCode: 'ABC' });
  });

  it('asks nothing while disabled or with no map', () => {
    expect(renderHook(() => usePhotoTags({ mapId: 'm1', enabled: false })).result.current).toMatchObject({ tags: null, loading: false });
    expect(renderHook(() => usePhotoTags({})).result.current).toMatchObject({ tags: null, loading: false });
    expect(getPhotoTags).not.toHaveBeenCalled();
  });

  it('shows the tags the map page loaded at once, asking again quietly', async () => {
    await preloadPhotoTags({ mapId: 'm1' });
    getPhotoTags.mockResolvedValue({ tags: [TAGS[0]] });
    const { result } = renderHook(() => usePhotoTags({ mapId: 'm1' }));
    expect(result.current).toMatchObject({ tags: TAGS, loading: false });
    await waitFor(() => expect(result.current.tags).toEqual([TAGS[0]]));
  });

  it('asks again when photos change, and says so when that fails with nothing kept', async () => {
    const { result, rerender } = renderHook((props) => usePhotoTags(props), { initialProps: { mapId: 'm1', version: 0 } });
    await waitFor(() => expect(result.current.tags).toEqual(TAGS));
    getPhotoTags.mockResolvedValue({ tags: [] });
    rerender({ mapId: 'm1', version: 1 });
    await waitFor(() => expect(result.current.tags).toEqual([]));
    expect(getPhotoTags).toHaveBeenCalledTimes(2);

    clearPanelCache();
    getPhotoTags.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No answer from the server.' }));
    const failed = renderHook((props) => usePhotoTags(props), { initialProps: { mapId: 'm2', version: 0 } });
    await waitFor(() => expect(failed.result.current.error).toBe('No answer from the server.'));
    failed.rerender({ mapId: 'm2', version: 1 });
    await waitFor(() => expect(failed.result.current).toMatchObject({ loading: false, error: 'The tags could not be loaded.' }));
  });

  it('puts in the tags a change answered with', async () => {
    const { result } = renderHook(() => usePhotoTags({ mapId: 'm1' }));
    await waitFor(() => expect(result.current.tags).toEqual(TAGS));
    act(() => result.current.setTags([{ tag: 'Dusk', count: 3 }]));
    expect(result.current.tags).toEqual([{ tag: 'Dusk', count: 3 }]);
    // Kept: the next one shows it at once
    expect(renderHook(() => usePhotoTags({ mapId: 'm1' })).result.current.tags).toEqual([{ tag: 'Dusk', count: 3 }]);
  });
});
