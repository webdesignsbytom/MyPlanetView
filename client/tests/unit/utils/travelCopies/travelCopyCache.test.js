// @vitest-environment node
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { getMapTravelCopies, getTravelCopy } from '@/api/travelCopiesApi';
import { clearPanelCache, recall, remember } from '@/utils/data/panelCache';
import {
  fetchTravelCopies,
  fetchTravelCopy,
  forgetCopiedOnto,
  keptTravelCopies,
  keptTravelCopy,
  loadTravelCopy,
  preloadTravelCopies,
  rememberTravelCopy,
  waitingForAnswer,
} from '@/utils/travelCopies/travelCopyCache';

vi.mock('@/api/travelCopiesApi', () => ({ getMapTravelCopies: vi.fn(), getTravelCopy: vi.fn() }));

// A map's requests to copy travels, kept for the visit (8 Dec 2026, the user's choice)
const request = (id, extra = {}) => ({
  id,
  status: 'PENDING',
  canDecide: true,
  fromMap: { id: 'family', name: 'The Morgans' },
  toMap: { id: 'mine', name: 'Mine' },
  progress: { done: 0 },
  ...extra,
});
const LISTS = {
  incoming: [request('r1'), request('r2', { canDecide: false }), request('r3', { status: 'DONE' })],
  outgoing: [request('r4', { fromMap: { id: 'other' }, toMap: { id: 'family' } })],
};

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
  getTravelCopy.mockImplementation((id) => Promise.resolve({ request: request(id, { tripList: [{ id: 't1' }] }) }));
});

describe('preloadTravelCopies', () => {
  it('keeps the lists, and each request waiting on this map’s answer with its trips and photos', async () => {
    getMapTravelCopies.mockResolvedValue(LISTS);
    await preloadTravelCopies('family');
    expect(getMapTravelCopies).toHaveBeenCalledWith('family');
    expect(keptTravelCopies('family')).toEqual(LISTS);
    expect(getTravelCopy.mock.calls).toEqual([['r1']]);
    expect(keptTravelCopy('r1').tripList).toEqual([{ id: 't1' }]);
    expect(keptTravelCopy('r2')).toBeNull();
    expect(keptTravelCopies('mine')).toBeNull();
  });

  it('asks once while fresh, and settles even when a request fails', async () => {
    getMapTravelCopies.mockResolvedValue(LISTS);
    await Promise.all([preloadTravelCopies('family'), preloadTravelCopies('family')]);
    await preloadTravelCopies('family');
    expect(getMapTravelCopies).toHaveBeenCalledTimes(1);
    expect(getTravelCopy).toHaveBeenCalledTimes(1);
    getMapTravelCopies.mockRejectedValue(new Error('offline'));
    await expect(preloadTravelCopies('mine')).resolves.toBeUndefined();
  });

  it('names the requests waiting on an answer', () => {
    expect(waitingForAnswer(LISTS).map((r) => r.id)).toEqual(['r1']);
    expect(waitingForAnswer(null)).toEqual([]);
  });
});

describe('one request', () => {
  it('waits for the one on its way, else asks and keeps it', async () => {
    let answer;
    getTravelCopy.mockReturnValueOnce(new Promise((resolve) => (answer = resolve)));
    getMapTravelCopies.mockResolvedValue({ incoming: [request('r1')], outgoing: [] });
    const preloading = preloadTravelCopies('family');
    await vi.waitFor(() => expect(getTravelCopy).toHaveBeenCalledTimes(1));
    const loading = loadTravelCopy('r1');
    answer({ request: request('r1', { tripList: [] }) });
    expect((await loading).tripList).toEqual([]);
    await preloading;
    expect(getTravelCopy).toHaveBeenCalledTimes(1);

    expect((await loadTravelCopy('r9')).id).toBe('r9');
    expect(keptTravelCopy('r9').id).toBe('r9');
  });

  it('gives a change made while it was on its way, never the older answer', async () => {
    getMapTravelCopies.mockResolvedValue({ incoming: [request('r1')], outgoing: [] });
    await preloadTravelCopies('family');
    let answer;
    getTravelCopy.mockReturnValueOnce(new Promise((resolve) => (answer = resolve)));
    const fetching = fetchTravelCopy('r1');
    rememberTravelCopy(request('r1', { status: 'APPROVED' }));
    answer({ request: request('r1') });
    expect((await fetching).status).toBe('APPROVED');
    expect(keptTravelCopy('r1').status).toBe('APPROVED');
  });
});

describe('rememberTravelCopy', () => {
  it('keeps a changed request in its own place and in both its maps’ lists, the rest as it was', async () => {
    getMapTravelCopies.mockImplementation((mapId) =>
      Promise.resolve(mapId === 'family' ? { incoming: [request('r1')], outgoing: [] } : { incoming: [], outgoing: [request('r1')] }),
    );
    await preloadTravelCopies('family');
    await fetchTravelCopies('mine');
    rememberTravelCopy({ id: 'r1', status: 'APPROVED', fromMap: { id: 'family' }, toMap: { id: 'mine' }, progress: { done: 3 } });
    expect(keptTravelCopy('r1')).toMatchObject({ status: 'APPROVED', progress: { done: 3 }, tripList: [{ id: 't1' }] });
    expect(keptTravelCopies('family').incoming[0]).toMatchObject({ status: 'APPROVED', canDecide: true });
    expect(keptTravelCopies('mine').outgoing[0].status).toBe('APPROVED');
    // Nothing else is made up
    rememberTravelCopy(null);
    rememberTravelCopy({ id: 'r8', status: 'DONE', fromMap: { id: 'elsewhere' } });
    expect(keptTravelCopy('r8')).toBeNull();
    expect(keptTravelCopies('elsewhere')).toBeNull();
  });

  it('fetches the lists afresh and keeps them', async () => {
    getMapTravelCopies.mockResolvedValue({ incoming: [request('r1')] });
    expect(await fetchTravelCopies('family')).toEqual({ incoming: [request('r1')], outgoing: [] });
    expect(keptTravelCopies('family')).toEqual({ incoming: [request('r1')], outgoing: [] });
  });
});

// 1 Jan 2027, the browser test run's finding 31: photos added away from a map's page didn't show on it
describe('forgetCopiedOnto', () => {
  it('drops what the map page kept of the map a copy goes onto, the map it comes from staying', () => {
    const album = (mapId) => `photos:${JSON.stringify([mapId, null, null, null, false, 30, true])}`;
    remember(album('mine'), { photos: [], nextCursor: null, total: 0 });
    remember('photo-groups:map:mine', { total: 0 });
    remember(album('family'), { photos: [], nextCursor: null, total: 9 });
    forgetCopiedOnto(request('r1', { status: 'APPROVED' }));
    expect(recall(album('mine'))).toBeNull();
    expect(recall('photo-groups:map:mine')).toBeNull();
    expect(recall(album('family'))).toEqual({ photos: [], nextCursor: null, total: 9 });
  });

  it('does nothing for a request with no map it goes onto', () => {
    remember('photo-groups:map:mine', { total: 0 });
    forgetCopiedOnto(null);
    forgetCopiedOnto({ id: 'r9', status: 'DONE' });
    expect(recall('photo-groups:map:mine')).toEqual({ total: 0 });
  });
});
