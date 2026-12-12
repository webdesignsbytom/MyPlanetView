// The community counts in mock mode (src/dev/mock/community.js; docs/API.md "Community counts"):
// the server's rule (compared here) over the store, and its route.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/communityCounts.js';
import { COMMUNITY_COUNT_MIN, MOCK_COLOURED_IN_KEY, countriesColouredIn, shownCount } from '@/dev/mock/community';
import { HOME_MAP, db, freshStore, get, registerAllRoutes, signOut } from './mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

describe('the rule, as the server’s', () => {
  it('shows the same counts', () => {
    expect(COMMUNITY_COUNT_MIN).toBe(server.COMMUNITY_COUNT_MIN);
    for (const count of [0, 999, 1000, 48210, null, 1000.5, '5000']) expect(shownCount(count)).toBe(server.shownCount(count));
  });
});

describe('GET /api/community', () => {
  it('counts other people’s and the store’s maps’ countries visited or lived in, for anyone', async () => {
    signOut();
    const own = countriesColouredIn() - db().othersColouredIn;
    expect(own).toBeGreaterThan(0);
    expect((await get('/api/community')).data).toEqual({ countriesColouredIn: 48173 + own });
  });

  it('counts countries and the UK’s nations, never a wish, a region or a special place', () => {
    const before = countriesColouredIn();
    db().visits.push(
      { mapId: HOME_MAP, countryCode: 'XE', status: 'VISITED' },
      { mapId: HOME_MAP, countryCode: 'KE', status: 'LIVED' },
      { mapId: HOME_MAP, countryCode: 'BR', status: 'WANT_TO_GO' },
      { mapId: HOME_MAP, countryCode: 'XH', status: 'VISITED' },
      { mapId: HOME_MAP, countryCode: 'AQ', status: 'VISITED' },
    );
    expect(countriesColouredIn()).toBe(before + 2);
  });

  it('takes this browser’s number of other people’s, and says nothing below the minimum', async () => {
    localStorage.setItem(MOCK_COLOURED_IN_KEY, '0');
    expect((await get('/api/community')).data).toEqual({ countriesColouredIn: null });
    localStorage.setItem(MOCK_COLOURED_IN_KEY, '5000');
    expect((await get('/api/community')).data.countriesColouredIn).toBeGreaterThan(5000);
  });
});
