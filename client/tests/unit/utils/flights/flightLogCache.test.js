// @vitest-environment node
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { getMapFlights } from '@/api/flightsApi';
import { loadAirports } from '@/utils/flights/airports';
import { clearPanelCache } from '@/utils/data/panelCache';
import { fetchFlightLog, keptFlightLog, loadFlightLog, preloadFlightLog } from '@/utils/flights/flightLogCache';

vi.mock('@/api/flightsApi', () => ({ getMapFlights: vi.fn() }));
vi.mock('@/utils/flights/airports', () => ({ loadAirports: vi.fn() }));

// The flight log, kept for the visit (8 Dec 2026, the user's choice: loaded behind the map's
// loading screen, so it opens with no wait)
const LOG = { flights: [{ id: 'f1', from: 'LHR', to: 'FCO' }], totals: { flights: 1, airports: ['FCO', 'LHR'] } };
const EMPTY = { flights: [], totals: { flights: 0, airports: [] } };

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
  loadAirports.mockResolvedValue({});
});

describe('preloadFlightLog', () => {
  it('keeps the log, and loads the airports only when it has flights', async () => {
    getMapFlights.mockResolvedValue(LOG);
    await preloadFlightLog('m1');
    expect(getMapFlights).toHaveBeenCalledWith('m1');
    expect(keptFlightLog('m1')).toEqual(LOG);
    expect(loadAirports).toHaveBeenCalledTimes(1);

    getMapFlights.mockResolvedValue(EMPTY);
    await preloadFlightLog('m2');
    expect(keptFlightLog('m2')).toEqual(EMPTY);
    expect(loadAirports).toHaveBeenCalledTimes(1);
    expect(keptFlightLog('m3')).toBeNull();
  });

  it('asks once while it’s fresh, and settles even when the request or the airports fail', async () => {
    getMapFlights.mockResolvedValue(LOG);
    await Promise.all([preloadFlightLog('m1'), preloadFlightLog('m1')]);
    expect(getMapFlights).toHaveBeenCalledTimes(1);

    loadAirports.mockRejectedValue(new Error('offline'));
    getMapFlights.mockResolvedValue(LOG);
    await expect(preloadFlightLog('m2')).resolves.toBeUndefined();
    getMapFlights.mockRejectedValue(new Error('offline'));
    await expect(preloadFlightLog('m3')).resolves.toBeUndefined();
    expect(keptFlightLog('m3')).toBeNull();
  });
});

describe('loadFlightLog and fetchFlightLog', () => {
  it('waits for the log on its way rather than asking twice', async () => {
    let answer;
    getMapFlights.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    preloadFlightLog('m1');
    const loading = loadFlightLog('m1');
    answer(LOG);
    expect(await loading).toEqual(LOG);
    expect(getMapFlights).toHaveBeenCalledTimes(1);
  });

  it('asks afresh, and an older answer still on its way never replaces it', async () => {
    let answerOld;
    getMapFlights.mockReturnValueOnce(new Promise((resolve) => (answerOld = resolve)));
    const old = preloadFlightLog('m1');
    const newer = { ...LOG, flights: [...LOG.flights, { id: 'f2', from: 'FCO', to: 'LHR' }] };
    getMapFlights.mockResolvedValueOnce(newer);
    expect(await fetchFlightLog('m1')).toEqual(newer);
    answerOld(LOG);
    await old;
    expect(keptFlightLog('m1')).toEqual(newer);
  });

  it('asks again when the log on its way fails, and fails as that request does', async () => {
    getMapFlights.mockRejectedValueOnce(new Error('first')).mockResolvedValueOnce(LOG);
    preloadFlightLog('m1');
    expect(await loadFlightLog('m1')).toEqual(LOG);
    getMapFlights.mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'Not found.' }));
    await expect(fetchFlightLog('m2')).rejects.toMatchObject({ friendlyMessage: 'Not found.' });
  });
});
