// @vitest-environment node
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { getPin, getPinDetails } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import { fetchPin, forgetPin, keptPin, loadPin, preloadPinDetails, rememberPin } from '@/utils/map/pinDetailCache';

vi.mock('@/api/travelApi', () => ({ getPin: vi.fn(), getPinDetails: vi.fn() }));

// Every pin on a map, kept for the visit (8 Dec 2026, the user's choice: a pin opened on a
// country's own map loaded every time)
const MAP = { mapId: 'map-1' };
const SHARED = { shareCode: 'ABCD-EFGH-JKMN' };
const pin = (id, extra = {}) => ({ id, name: id, countryCode: 'FR', visits: [], ...extra });

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
});

describe('preloadPinDetails', () => {
  it('keeps each pin of the one reply under its own key, a link’s apart from the map’s', async () => {
    getPinDetails.mockResolvedValue({ pins: [pin('p1'), pin('p2', { name: 'Le Marais' })] });
    await preloadPinDetails(MAP);
    expect(getPinDetails).toHaveBeenCalledWith(MAP);
    expect(keptPin(MAP, 'p1')).toEqual(pin('p1'));
    expect(keptPin(MAP, 'p2').name).toBe('Le Marais');
    expect(keptPin(MAP, 'p3')).toBeNull();
    expect(keptPin(SHARED, 'p1')).toBeNull();
    expect(keptPin({ mapId: 'map-2' }, 'p1')).toBeNull();
  });

  it('asks once while they’re fresh, and settles even when the request fails', async () => {
    getPinDetails.mockResolvedValue({ pins: [pin('p1')] });
    await Promise.all([preloadPinDetails(MAP), preloadPinDetails(MAP)]);
    await preloadPinDetails(MAP);
    expect(getPinDetails).toHaveBeenCalledTimes(1);
    getPinDetails.mockRejectedValue(new Error('offline'));
    await expect(preloadPinDetails(SHARED)).resolves.toBeUndefined();
  });

  it('never replaces a pin changed or deleted here after it was asked for', async () => {
    let answer;
    getPinDetails.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const loading = preloadPinDetails(MAP);
    rememberPin(MAP, pin('p1', { name: 'Changed' }));
    forgetPin(MAP, 'p2');
    answer({ pins: [pin('p1', { name: 'Old' }), pin('p2'), pin('p3')] });
    await loading;
    expect(keptPin(MAP, 'p1').name).toBe('Changed');
    expect(keptPin(MAP, 'p2')).toBeNull();
    expect(keptPin(MAP, 'p3')).toEqual(pin('p3'));
  });
});

describe('loadPin and fetchPin', () => {
  it('waits for the pins on their way rather than asking for one alone', async () => {
    let answer;
    getPinDetails.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    preloadPinDetails(MAP);
    const loading = loadPin(MAP, 'p1');
    answer({ pins: [pin('p1')] });
    expect(await loading).toEqual(pin('p1'));
    expect(getPin).not.toHaveBeenCalled();
  });

  it('asks for one not among them alone, and keeps it', async () => {
    getPin.mockResolvedValue({ pin: pin('p9') });
    expect(await loadPin(SHARED, 'p9')).toEqual(pin('p9'));
    expect(getPin).toHaveBeenCalledWith(SHARED, 'p9');
    expect(keptPin(SHARED, 'p9')).toEqual(pin('p9'));
  });

  it('gives a change made while it was on its way, never the older answer', async () => {
    let answer;
    getPin.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const fetching = fetchPin(MAP, 'p1');
    rememberPin(MAP, pin('p1', { name: 'Changed' }));
    answer({ pin: pin('p1', { name: 'Old' }) });
    expect((await fetching).name).toBe('Changed');
    expect(keptPin(MAP, 'p1').name).toBe('Changed');
  });

  it('fails as the request does', async () => {
    getPin.mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'Not found.' }));
    await expect(loadPin(MAP, 'p7')).rejects.toMatchObject({ friendlyMessage: 'Not found.' });
  });
});
