// useSlideshowPhotos and useSlideshowMoments: what a slideshow plays
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import useSlideshowMoments from '@/hooks/useSlideshowMoments';
import useSlideshowPhotos from '@/hooks/useSlideshowPhotos';
import { getMomentPage, getPhotoPage } from '@/api/travelApi';
import { getPhotoShowPage } from '@/api/photoShowsApi';

vi.mock('@/api/travelApi', () => ({ getMomentPage: vi.fn(), getPhotoPage: vi.fn() }));
vi.mock('@/api/photoShowsApi', () => ({ getPhotoShowPage: vi.fn() }));

const photo = (id, extra = {}) => ({ id, ...extra });
const ids = (list) => list.map((item) => item.id);

beforeEach(() => vi.resetAllMocks());

describe('useSlideshowPhotos', () => {
  it('pages the photos with their display copies, skipping videos with nothing to play', async () => {
    getPhotoPage.mockResolvedValueOnce({
      photos: [photo('p1'), photo('v1', { kind: 'VIDEO' }), photo('v2', { kind: 'VIDEO', videoUrl: 'v2.m3u8' })],
      nextCursor: 'c1',
    });
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', country: 'FR', order: 'taken' }));
    expect(result.current.loading).toBe(true);
    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(ids(result.current.photos)).toEqual(['p1', 'v2']);
    expect(result.current.complete).toBe(false);
    expect(getPhotoPage).toHaveBeenCalledWith({
      mapId: 'm1',
      tripId: undefined,
      shareCode: undefined,
      country: 'FR',
      order: 'taken',
      seed: undefined,
      display: true,
      limit: 30,
      cursor: null,
    });
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p2')], nextCursor: null });
    act(() => result.current.loadMore());
    await waitFor(() => expect(result.current.complete).toBe(true));
    expect(ids(result.current.photos)).toEqual(['p1', 'v2', 'p2']);
    expect(getPhotoPage.mock.calls[1][0].cursor).toBe('c1');
  });

  // For the show's middle advert (docs/adverts/PLACEMENTS.md, 29 Dec 2026)
  it('says how many the whole show holds, from its first page', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: 'c1', total: 40 });
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', order: 'taken' }));
    expect(result.current.total).toBe(null);
    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.total).toBe(40);
    // The next pages don't say: it stays
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p2')], nextCursor: null });
    act(() => result.current.loadMore());
    await waitFor(() => expect(result.current.complete).toBe(true));
    expect(result.current.total).toBe(40);
  });

  it('has no total when the reply doesn’t say', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: null });
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', order: 'taken' }));
    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.total).toBe(null);
  });

  // A year's look back (8 Dec 2026): the photos shot between two days
  it('asks for the photos shot between a show’s two days', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: null });
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', order: 'taken', shotFrom: '2025-01-14', shotTo: '2026-01-14' }));
    await waitFor(() => expect(result.current.complete).toBe(true));
    expect(getPhotoPage.mock.calls[0][0]).toMatchObject({ mapId: 'm1', order: 'taken', shotFrom: '2025-01-14', shotTo: '2026-01-14' });
  });

  // The album's search played (docs/API.md "Photo tags and search"; 15 Dec 2026)
  it('asks for a search’s photos', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: null });
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', order: 'taken', search: { tag: 'sunset', momentKind: 'SAFARI' } }));
    await waitFor(() => expect(result.current.complete).toBe(true));
    expect(getPhotoPage.mock.calls[0][0]).toMatchObject({ mapId: 'm1', order: 'taken', tag: 'sunset', momentKind: 'SAFARI' });
  });

  // A shared slideshow (25 Nov 2026): its own photos, in its own order where the others go by date
  // Photos chosen in the photo album ("Play these"; 17 Dec 2026, the user's redesign)
  it('plays photos it was given, oldest taken first, fetching nothing', () => {
    const photos = [
      { id: 'b', kind: 'PHOTO', takenAt: '2020-01-01', displayUrl: '/b' },
      { id: 'v', kind: 'VIDEO', videoState: 'PROCESSING', takenAt: '2019-01-01' },
      { id: 'a', kind: 'PHOTO', takenAt: '2015-01-01', displayUrl: '/a' },
    ];
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', photos, order: 'taken' }));
    expect(result.current.photos.map((p) => p.id)).toEqual(['a', 'b']);
    expect(result.current.complete).toBe(true);
    expect(result.current.total).toBe(2);
    expect(result.current.loading).toBe(false);
    expect(getPhotoPage).not.toHaveBeenCalled();
  });

  it('plays a shared slideshow’s photos by its code, in its order or shuffled', async () => {
    getPhotoShowPage.mockResolvedValue({ photos: [photo('p2'), photo('p1')], nextCursor: null });
    const { result, rerender } = renderHook((props) => useSlideshowPhotos(props), {
      initialProps: { showCode: 'SPN2-SHW8-TRP5', order: 'taken', seed: 4 },
    });
    await waitFor(() => expect(result.current.complete).toBe(true));
    expect(ids(result.current.photos)).toEqual(['p2', 'p1']);
    expect(getPhotoShowPage).toHaveBeenCalledWith('SPN2-SHW8-TRP5', { order: 'show', seed: 4, cursor: null, limit: 30 });
    expect(getPhotoPage).not.toHaveBeenCalled();
    rerender({ showCode: 'SPN2-SHW8-TRP5', order: 'shuffle', seed: 4 });
    await waitFor(() => expect(getPhotoShowPage).toHaveBeenLastCalledWith('SPN2-SHW8-TRP5', { order: 'shuffle', seed: 4, cursor: null, limit: 30 }));
  });

  it('asks for one page at a time', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: 'c1' });
    getPhotoPage.mockReturnValueOnce(new Promise(() => {}));
    const { result } = renderHook(() => useSlideshowPhotos({ tripId: 't1', order: 'taken' }));
    await waitFor(() => expect(result.current.loading).toBe(false));
    act(() => result.current.loadMore());
    act(() => result.current.loadMore());
    expect(getPhotoPage).toHaveBeenCalledTimes(2);
  });

  it('says the shuffle went stale when the server lost its place (a 400 on a later page)', async () => {
    getPhotoPage.mockResolvedValueOnce({ photos: [photo('p1')], nextCursor: 'c1' });
    getPhotoPage.mockRejectedValueOnce(Object.assign(new Error('x'), { response: { status: 400 } }));
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', order: 'shuffle', seed: 's1' }));
    await waitFor(() => expect(result.current.loading).toBe(false));
    act(() => result.current.loadMore());
    await waitFor(() => expect(result.current.stale).toBe(true));
    expect(result.current.error).toBeNull();
  });

  it('says why the photos couldn’t be loaded otherwise', async () => {
    getPhotoPage.mockRejectedValueOnce(Object.assign(new Error('x'), { response: { status: 400 }, friendlyMessage: 'Bad seed.' }));
    const { result } = renderHook(() => useSlideshowPhotos({ mapId: 'm1', order: 'shuffle', seed: 's1' }));
    await waitFor(() => expect(result.current.error).toBe('Bad seed.'));
    expect(result.current.stale).toBe(false);
  });

  it('starts again from the first page on a new run', async () => {
    getPhotoPage.mockResolvedValue({ photos: [photo('p1')], nextCursor: null });
    const { result, rerender } = renderHook(({ run }) => useSlideshowPhotos({ shareCode: 'ABC', order: 'shuffle', seed: 's1', run }), {
      initialProps: { run: 0 },
    });
    await waitFor(() => expect(result.current.complete).toBe(true));
    rerender({ run: 1 });
    expect(result.current.photos).toEqual([]);
    await waitFor(() => expect(result.current.complete).toBe(true));
    expect(getPhotoPage).toHaveBeenCalledTimes(2);
    expect(getPhotoPage.mock.calls[1][0]).toMatchObject({ shareCode: 'ABC', seed: 's1', cursor: null });
  });
});

describe('useSlideshowMoments', () => {
  const moment = (id, happenedOn = '2020-01-01') => ({ id, happenedOn });

  it('gathers the dated moments, oldest first, leaving undated notes out', async () => {
    getMomentPage.mockResolvedValueOnce({ moments: [moment('a'), moment('note', null)], nextCursor: 'c1' });
    getMomentPage.mockResolvedValueOnce({ moments: [moment('b', '2021-01-01')], nextCursor: null });
    const { result } = renderHook(() => useSlideshowMoments({ source: { mapId: 'm1' }, country: 'FR' }));
    expect(result.current.ready).toBe(false);
    await waitFor(() => expect(result.current.ready).toBe(true));
    expect(ids(result.current.moments)).toEqual(['a', 'b']);
    expect(getMomentPage).toHaveBeenNthCalledWith(1, { mapId: 'm1', tripId: undefined, shareCode: undefined, country: 'FR', cursor: undefined, limit: 60 });
    expect(getMomentPage.mock.calls[1][0].cursor).toBe('c1');
  });

  // A year's look back (8 Dec 2026): only the moments dated between its two days
  it('keeps to the moments between a show’s two days, the second not included', async () => {
    getMomentPage.mockResolvedValueOnce({
      moments: [moment('before', '2025-01-13'), moment('first', '2025-01-14'), moment('month', '2025-06-01T00:00:00.000Z'), moment('last', '2026-01-14')],
      nextCursor: null,
    });
    const { result } = renderHook(() => useSlideshowMoments({ source: { mapId: 'm1', shotFrom: '2025-01-14', shotTo: '2026-01-14' } }));
    await waitFor(() => expect(result.current.ready).toBe(true));
    expect(ids(result.current.moments)).toEqual(['first', 'month']);
  });

  it('stops after five pages', async () => {
    getMomentPage.mockResolvedValue({ moments: [moment('a')], nextCursor: 'more' });
    const { result } = renderHook(() => useSlideshowMoments({ source: { tripId: 't1' } }));
    await waitFor(() => expect(result.current.ready).toBe(true));
    expect(getMomentPage).toHaveBeenCalledTimes(5);
    expect(getMomentPage.mock.calls[0][0].country).toBeUndefined();
  });

  it('has none and is ready at once for a shuffled show', () => {
    const { result } = renderHook(() => useSlideshowMoments({ source: { mapId: 'm1' }, enabled: false }));
    expect(result.current).toEqual({ moments: [], ready: true });
    expect(getMomentPage).not.toHaveBeenCalled();
  });

  it('never stops the show when they can’t be loaded', async () => {
    getMomentPage.mockRejectedValue(new Error('offline'));
    const { result } = renderHook(() => useSlideshowMoments({ source: { shareCode: 'ABC' } }));
    await waitFor(() => expect(result.current.ready).toBe(true));
    expect(result.current.moments).toEqual([]);
  });
});
