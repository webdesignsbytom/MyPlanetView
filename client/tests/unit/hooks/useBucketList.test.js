import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import useBucketList, { preloadBucketList } from '@/hooks/useBucketList';
import { addBucketItem, createMoment, deleteBucketItem, deleteMoment, getBucketList, reorderBucketList, updateBucketItem } from '@/api/travelApi';
import { clearPanelCache, recall } from '@/utils/data/panelCache';
import { trackBucketTicked } from '@/utils/analytics/siteActions';

vi.mock('@/api/travelApi', () => ({
  getBucketList: vi.fn(),
  addBucketItem: vi.fn(),
  updateBucketItem: vi.fn(),
  deleteBucketItem: vi.fn(),
  reorderBucketList: vi.fn(),
  createMoment: vi.fn(),
  deleteMoment: vi.fn(),
}));
vi.mock('@/utils/analytics/siteActions', () => ({ trackBucketTicked: vi.fn() }));

const MAP = { id: 'm1', name: 'Our map', splitUk: true, canEdit: true };
const item = (id, extra = {}) => ({ id, title: `Thing ${id}`, notes: null, countryCode: null, landmark: null, done: false, moment: null, ...extra });
const reply = (items) => ({ map: MAP, items, progress: { items: items.length, done: items.filter((it) => it.done).length } });
const ids = (result) => result.current.items.map((it) => it.id);

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
  getBucketList.mockResolvedValue(reply([item('a'), item('b', { done: true, moment: { id: 'mo-b' } }), item('c')]));
});

async function loaded() {
  const hook = renderHook(() => useBucketList('m1'));
  await waitFor(() => expect(hook.result.current.loading).toBe(false));
  return hook;
}

describe('useBucketList', () => {
  it('loads a map’s list with its map and progress, and keeps it for the visit', async () => {
    const { result } = renderHook(() => useBucketList('m1'));
    expect(result.current.loading).toBe(true);
    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.map).toEqual(MAP);
    expect(ids(result)).toEqual(['a', 'b', 'c']);
    expect(result.current.progress).toEqual({ items: 3, done: 1 });
    expect(recall('bucket-list:m1').items).toHaveLength(3);
  });

  it('opens at once from the list the map page fetched behind its loading screen', async () => {
    await preloadBucketList('m1');
    const { result } = renderHook(() => useBucketList('m1'));
    expect(result.current.loading).toBe(false);
    expect(ids(result)).toEqual(['a', 'b', 'c']);
  });

  // A tick deleted from a country's moments or the timeline goes from the list the next time it opens
  it('opens from its copy, then asks again quietly and shows what changed meanwhile', async () => {
    const first = await loaded();
    first.unmount();
    getBucketList.mockResolvedValue(reply([item('a'), item('b'), item('c')]));
    const { result } = renderHook(() => useBucketList('m1'));
    expect(result.current.loading).toBe(false);
    expect(result.current.progress).toEqual({ items: 3, done: 1 });
    await waitFor(() => expect(result.current.progress).toEqual({ items: 3, done: 0 }));
    expect(getBucketList).toHaveBeenCalledTimes(2);
    expect(recall('bucket-list:m1').progress).toEqual({ items: 3, done: 0 });
  });

  // 14 Dec 2026, the user's wish: no spinner every time the page opens, however long since
  it('opens from its copy however old it is (the visit’s), and asks again quietly', async () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    try {
      await preloadBucketList('m1');
      vi.setSystemTime(Date.now() + 3 * 60 * 60 * 1000);
      getBucketList.mockResolvedValue(reply([item('a'), item('d')]));
      const { result } = renderHook(() => useBucketList('m1'));
      expect(result.current.loading).toBe(false);
      expect(ids(result)).toEqual(['a', 'b', 'c']);
      await waitFor(() => expect(ids(result)).toEqual(['a', 'd']));
    } finally {
      vi.useRealTimers();
    }
  });

  it('asks for nothing when off or without a map', () => {
    const off = renderHook(() => useBucketList('m1', { enabled: false }));
    const none = renderHook(() => useBucketList(null));
    expect(off.result.current.loading).toBe(false);
    expect(none.result.current.loading).toBe(false);
    expect(getBucketList).not.toHaveBeenCalled();
  });

  it('says when it couldn’t be loaded', async () => {
    getBucketList.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    const { result } = renderHook(() => useBucketList('m1'));
    await waitFor(() => expect(result.current.error).toBe('Offline.'));
  });

  it('adds, changes and deletes things, counting as it goes', async () => {
    const { result } = await loaded();
    addBucketItem.mockResolvedValue({ item: item('d') });
    await act(() => result.current.add({ title: 'Thing d' }));
    expect(addBucketItem).toHaveBeenCalledWith('m1', { title: 'Thing d' });
    expect(ids(result)).toEqual(['a', 'b', 'c', 'd']);
    expect(result.current.progress).toEqual({ items: 4, done: 1 });

    updateBucketItem.mockResolvedValue({ item: item('a', { title: 'Renamed' }) });
    await act(() => result.current.update('a', { title: 'Renamed' }));
    expect(result.current.items[0].title).toBe('Renamed');

    deleteBucketItem.mockResolvedValue({ deleted: true });
    await act(() => result.current.remove('b'));
    expect(ids(result)).toEqual(['a', 'c', 'd']);
    expect(result.current.progress).toEqual({ items: 3, done: 0 });
  });

  it('moves a thing up or down at once, then saves the order; never past the ends', async () => {
    const { result } = await loaded();
    reorderBucketList.mockResolvedValue({});
    await act(() => result.current.move('c', -1));
    expect(ids(result)).toEqual(['a', 'c', 'b']);
    expect(reorderBucketList).toHaveBeenCalledWith('m1', ['a', 'c', 'b']);
    await act(() => result.current.move('a', -1));
    expect(reorderBucketList).toHaveBeenCalledTimes(1);
  });

  it('reads the list again when a new order is refused', async () => {
    const { result } = await loaded();
    reorderBucketList.mockRejectedValue(new Error('refused'));
    await act(async () => {
      await expect(result.current.move('a', 1)).rejects.toThrow('refused');
    });
    expect(ids(result)).toEqual(['a', 'b', 'c']);
  });

  it('ticks a thing off as a moment of its own, then answers with it and the list’s progress', async () => {
    const { result } = await loaded();
    createMoment.mockResolvedValue({ moment: { id: 'mo-a', bucketItemId: 'a' } });
    getBucketList.mockResolvedValue(reply([item('a', { done: true, moment: { id: 'mo-a' } }), item('b', { done: true, moment: { id: 'mo-b' } }), item('c')]));
    let answer;
    await act(async () => {
      answer = await result.current.tick('a', { countryCode: 'MX', happenedOn: '2024-12-01', datePrecision: 'DAY' });
    });
    expect(createMoment).toHaveBeenCalledWith('m1', { countryCode: 'MX', happenedOn: '2024-12-01', datePrecision: 'DAY', bucketItemId: 'a' });
    expect(answer).toEqual({ moment: { id: 'mo-a', bucketItemId: 'a' }, item: expect.objectContaining({ id: 'a', done: true }), progress: { items: 3, done: 2 } });
    expect(result.current.progress).toEqual({ items: 3, done: 2 });
    // Counted for analytics with the list's numbers alone
    expect(trackBucketTicked).toHaveBeenCalledWith({ items: 3, done: 2 });
  });

  it('counts nothing when the tick is refused', async () => {
    const { result } = await loaded();
    createMoment.mockRejectedValue(new Error('refused'));
    await act(async () => {
      await expect(result.current.tick('a', {})).rejects.toThrow('refused');
    });
    expect(trackBucketTicked).not.toHaveBeenCalled();
  });

  it('takes a tick off by deleting its moment', async () => {
    const { result } = await loaded();
    deleteMoment.mockResolvedValue({});
    getBucketList.mockResolvedValue(reply([item('a'), item('b'), item('c')]));
    await act(() => result.current.untick('b'));
    expect(deleteMoment).toHaveBeenCalledWith('mo-b');
    expect(result.current.items[1]).toMatchObject({ done: false, moment: null });
    expect(result.current.progress).toEqual({ items: 3, done: 0 });
    // Nothing to take off on a thing not done
    await act(() => result.current.untick('a'));
    expect(deleteMoment).toHaveBeenCalledTimes(1);
  });
});
