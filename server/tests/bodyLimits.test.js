import { describe, it, expect } from 'vitest';
import { BODY_LIMIT, LARGE_BODY_LIMIT, takesLargeBody } from '../src/utils/bodyLimits.js';

// Audit 2 (22 Dec 2026), S5: 100 KB bodies, 2 MB only for the two imports
describe('takesLargeBody', () => {
  it('gives the two imports the larger body', () => {
    expect(takesLargeBody('/api/maps/map-1/imports/polarsteps')).toBe(true);
    expect(takesLargeBody('/api/maps/map-1/imports/polarsteps/')).toBe(true);
    expect(takesLargeBody('/api/users/admin/offers/import')).toBe(true);
  });

  it('keeps every other route, the open ones first, to the small body', () => {
    for (const path of [
      '/api/contact/create-new-contact-form',
      '/api/offers/seen',
      '/api/guess/ABCD2345EFGH/plays',
      '/api/maps/map-1',
      '/api/maps/map-1/imports/polarsteps/extra',
      '/api/maps/imports/polarsteps',
      '/api/users/admin/offers',
      '/x/api/users/admin/offers/import',
    ]) {
      expect(takesLargeBody(path)).toBe(false);
    }
  });

  it('refuses anything that is not an address', () => {
    expect(takesLargeBody(undefined)).toBe(false);
    expect(takesLargeBody(null)).toBe(false);
  });

  it('keeps the limits as they were chosen', () => {
    expect(BODY_LIMIT).toBe('100kb');
    expect(LARGE_BODY_LIMIT).toBe('2000kb');
  });
});
