import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import useMomentPage, { momentPageCacheEntry, preloadMomentPage, refreshMomentPage, rememberEmptyMomentPage } from '@/hooks/useMomentPage';
import { getMomentPage } from '@/api/travelApi';
import { clearPanelCache, recall } from '@/utils/data/panelCache';

vi.mock('@/api/travelApi', () => ({ getMomentPage: vi.fn() }));

const moment = (id, happenedOn = null) => ({ id, happenedOn });
const ids = (result) => result.current.moments.map((m) => m.id);
const FILTERS = { mapId: 'm1', country: 'FR' };

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
  getMomentPage.mockResolvedValue({ moments: [moment('a', '2019-05-01'), moment('c', '2021-01-01')], nextCursor: null });
});

describe('useMomentPage', () => {
  it('loads the first page with its filters', async () => {
    const { result } = renderHook(() => useMomentPage({ ...FILTERS, tripId: 't1' }));
    await waitFor(() => expect(ids(result)).toEqual(['a', 'c']));
    expect(getMomentPage).toHaveBeenCalledWith({ mapId: 'm1', tripId: 't1', shareCode: undefined, country: 'FR', limit: 30, cursor: undefined });
    expect(result.current.loading).toBe(false);
  });

  it('adds the next page, one at a time', async () => {
    getMomentPage.mockResolvedValueOnce({ moments: [moment('a', '2019-05-01')], nextCursor: '2019-05-01_a' });
    const { result } = renderHook(() => useMomentPage(FILTERS));
    await waitFor(() => expect(result.current.nextCursor).toBe('2019-05-01_a'));
    getMomentPage.mockResolvedValueOnce({ moments: [moment('b', '2020-01-01')], nextCursor: null });
    act(() => result.current.loadMore());
    await waitFor(() => expect(ids(result)).toEqual(['a', 'b']));
    expect(getMomentPage.mock.calls.at(-1)[0].cursor).toBe('2019-05-01_a');
  });

  it('asks nothing while disabled', () => {
    renderHook(() => useMomentPage({ ...FILTERS, enabled: false }));
    expect(getMomentPage).not.toHaveBeenCalled();
  });

  it('says why the moments couldn’t be loaded', async () => {
    getMomentPage.mockRejectedValue(new Error('x'));
    const { result } = renderHook(() => useMomentPage(FILTERS));
    await waitFor(() => expect(result.current.error).toBe('Moments could not be loaded.'));
  });

  it('puts a saved moment in its date order, undated last', async () => {
    const { result } = renderHook(() => useMomentPage(FILTERS));
    await waitFor(() => expect(result.current.moments).toHaveLength(2));
    act(() => result.current.saved(moment('b', '2020-06-01')));
    expect(ids(result)).toEqual(['a', 'b', 'c']);
    act(() => result.current.saved(moment('z')));
    // An edited moment moves to its new date
    act(() => result.current.saved(moment('a', '2022-01-01')));
    expect(ids(result)).toEqual(['b', 'c', 'a', 'z']);
  });

  it('loads the list again after a save when more pages are to come', async () => {
    getMomentPage.mockResolvedValue({ moments: [moment('a', '2019-05-01')], nextCursor: 'next' });
    const { result } = renderHook(() => useMomentPage(FILTERS));
    await waitFor(() => expect(result.current.nextCursor).toBe('next'));
    act(() => result.current.saved(moment('b', '2030-01-01')));
    await waitFor(() => expect(getMomentPage).toHaveBeenCalledTimes(2));
    expect(ids(result)).not.toContain('b');
  });

  it('takes a deleted moment out', async () => {
    const { result } = renderHook(() => useMomentPage(FILTERS));
    await waitFor(() => expect(result.current.moments).toHaveLength(2));
    act(() => result.current.removed('a'));
    expect(ids(result)).toEqual(['c']);
  });

  it('keeps the list in the panel cache, so it opens again at once', async () => {
    const first = renderHook(() => useMomentPage(FILTERS));
    await waitFor(() => expect(first.result.current.moments).toHaveLength(2));
    first.unmount();
    expect(recall(momentPageCacheEntry(FILTERS).key).moments).toHaveLength(2);
    getMomentPage.mockReturnValueOnce(new Promise(() => {}));
    const { result } = renderHook(() => useMomentPage(FILTERS));
    expect(ids(result)).toEqual(['a', 'c']);
    expect(result.current.loading).toBe(false);
  });

  it('takes a preloaded first page instead of asking again', async () => {
    await preloadMomentPage(FILTERS);
    expect(getMomentPage).toHaveBeenCalledWith({ ...FILTERS, cursor: undefined, limit: 30 });
    const { result } = renderHook(() => useMomentPage(FILTERS));
    expect(ids(result)).toEqual(['a', 'c']);
  });

  // The timeline's (17 Dec 2026, the user's wish): every page up to `pages` in its first load, so
  // its trips and moments come in together, preloaded and kept for the visit
  it('brings several pages in its first load when asked, as one list', async () => {
    getMomentPage
      .mockResolvedValueOnce({ moments: [moment('a', '2019-05-01')], nextCursor: 'p2' })
      .mockResolvedValueOnce({ moments: [moment('b', '2020-01-01')], nextCursor: 'p3' })
      .mockResolvedValueOnce({ moments: [moment('c', '2021-01-01')], nextCursor: null });
    const { result } = renderHook(() => useMomentPage({ mapId: 'm1', limit: 60, pages: 10 }));
    await waitFor(() => expect(ids(result)).toEqual(['a', 'b', 'c']));
    expect(result.current.nextCursor).toBeNull();
    expect(getMomentPage.mock.calls.map(([q]) => q.cursor)).toEqual([undefined, 'p2', 'p3']);
    expect(getMomentPage.mock.calls.every(([q]) => q.limit === 60 && q.mapId === 'm1')).toBe(true);
  });

  it('stops at `pages`, leaving the rest to "show more"', async () => {
    getMomentPage.mockImplementation(({ cursor }) => Promise.resolve({ moments: [moment(cursor || 'p1')], nextCursor: `${cursor || 'p1'}x` }));
    const { result } = renderHook(() => useMomentPage({ mapId: 'm1', pages: 3 }));
    await waitFor(() => expect(result.current.moments).toHaveLength(3));
    expect(getMomentPage).toHaveBeenCalledTimes(3);
    expect(result.current.nextCursor).toBe('p1xxx');
  });

  it('takes a preload of several pages, kept apart from the one-page list', async () => {
    const TIMELINE = { mapId: 'm1', limit: 60, pages: 10 };
    getMomentPage
      .mockResolvedValueOnce({ moments: [moment('a', '2019-05-01')], nextCursor: 'p2' })
      .mockResolvedValueOnce({ moments: [moment('b', '2020-01-01')], nextCursor: null });
    await preloadMomentPage(TIMELINE);
    expect(recall(momentPageCacheEntry({ mapId: 'm1', limit: 60 }).key)).toBeNull();
    getMomentPage.mockReturnValue(new Promise(() => {}));
    const { result } = renderHook(() => useMomentPage(TIMELINE));
    expect(ids(result)).toEqual(['a', 'b']);
    expect(result.current.loading).toBe(false);
  });

  it('shows a kept list for the whole visit when asked, not only 20 minutes', async () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    try {
      await preloadMomentPage(FILTERS);
      vi.setSystemTime(Date.now() + 21 * 60 * 1000);
      getMomentPage.mockReturnValue(new Promise(() => {}));
      const brief = renderHook(() => useMomentPage(FILTERS));
      expect(brief.result.current.moments).toEqual([]);
      expect(brief.result.current.loading).toBe(true);
      brief.unmount();
      const { result } = renderHook(() => useMomentPage({ ...FILTERS, showFor: Infinity }));
      expect(ids(result)).toEqual(['a', 'c']);
      expect(result.current.loading).toBe(false);
    } finally {
      vi.useRealTimers();
    }
  });

  // 17 Dec 2026, the user's report: the timeline drew a frame with its trips alone, as the kept
  // moments only came in once the hook's effect had run
  it('has a kept list from its very first render, and with none is loading from it', async () => {
    await preloadMomentPage(FILTERS);
    const renders = [];
    renderHook(() => {
      const list = useMomentPage(FILTERS);
      renders.push([list.moments.map((m) => m.id), list.loading]);
      return list;
    });
    expect(renders[0]).toEqual([['a', 'c'], false]);

    const fresh = [];
    getMomentPage.mockReturnValue(new Promise(() => {}));
    renderHook(() => {
      const list = useMomentPage({ mapId: 'm2' });
      fresh.push([list.moments.length, list.loading]);
      return list;
    });
    expect(fresh[0]).toEqual([0, true]);
  });

  it('fetches a kept list again after a change elsewhere, so it opens up to date', async () => {
    const TIMELINE = { mapId: 'm1', limit: 60, pages: 10 };
    await preloadMomentPage(TIMELINE);
    getMomentPage.mockResolvedValueOnce({ moments: [moment('a', '2019-05-01'), moment('n', '2020-02-02'), moment('c', '2021-01-01')], nextCursor: null });
    await refreshMomentPage(TIMELINE);
    getMomentPage.mockReturnValue(new Promise(() => {}));
    const { result } = renderHook(() => useMomentPage(TIMELINE));
    expect(ids(result)).toEqual(['a', 'n', 'c']);
  });

  it('opens a list the map says is empty without a spinner', () => {
    rememberEmptyMomentPage(FILTERS);
    getMomentPage.mockReturnValue(new Promise(() => {}));
    const { result } = renderHook(() => useMomentPage(FILTERS));
    expect(result.current.loading).toBe(false);
    expect(result.current.moments).toEqual([]);
  });
});
