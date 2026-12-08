import { describe, expect, it } from 'vitest';
import { MAP_ERROR_REASON_KEYS, mapErrorReason } from '@/utils/map/mapErrorReason';

// Why a map couldn't be opened, for the map page's look for each reason (9 Dec 2026, the user's wish)
const answered = (status) => Object.assign(new Error('x'), { response: { status, data: {} }, request: {} });

describe('mapErrorReason', () => {
  it('reads a 401 as a session that ended, and a 404 as a map not found or not shared', () => {
    expect(mapErrorReason(answered(401))).toBe('session');
    expect(mapErrorReason(answered(404))).toBe('notFound');
  });

  it('reads a request that got no answer as the server down or offline', () => {
    expect(mapErrorReason(Object.assign(new Error('Network Error'), { request: {} }))).toBe('offline');
  });

  it('leaves anything else to the plain card', () => {
    for (const status of [400, 403, 409, 429, 500, 503]) expect(mapErrorReason(answered(status))).toBeNull();
    // A request never sent, or no error at all
    expect(mapErrorReason(new Error('Bad setup'))).toBeNull();
    expect(mapErrorReason(null)).toBeNull();
    expect(mapErrorReason(undefined)).toBeNull();
  });

  it('names the three it knows', () => {
    expect(MAP_ERROR_REASON_KEYS).toEqual(['session', 'notFound', 'offline']);
  });
});
