// The community counts (docs/API.md "Community counts"; docs/history/HISTORY.md job 15): "48,210 countries
// coloured in on My Planet View" on the home and Pricing pages, counted by the server, kept an
// hour, and shown only from COMMUNITY_COUNT_MIN up.
import { afterAll, beforeEach, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp } from './helpers.js';
import { countCountriesColouredIn } from '../../src/domain/community.js';
import { communityCounts, forgetCommunityCounts } from '../../src/services/community.js';
import { REFERENCE_CACHE_CONTROL } from '../../src/controllers/places.js';
import { COMMUNITY_COUNT_MIN } from '../../src/utils/communityCounts.js';

afterAll(cleanUp);
beforeEach(() => forgetCommunityCounts());

const HOUR_MS = 60 * 60 * 1000;
const visit = (mapId, countryCode, status = 'VISITED') => ({ mapId, countryCode, status });

describe('the count', () => {
  it('counts countries and the UK’s nations visited or lived in: never a wish, a region, Antarctica or a pole', async () => {
    const map = await defaultMapOf((await signUp('Counter')).agent);
    const before = await countCountriesColouredIn();
    await prisma.countryVisit.createMany({
      data: [
        visit(map.id, 'FR'),
        visit(map.id, 'JP', 'LIVED'),
        // England, on a map that splits the UK
        visit(map.id, 'XE'),
        visit(map.id, 'PE', 'WANT_TO_GO'),
        // Hawaii (a region: it colours the US in too), Antarctica, the North Pole
        visit(map.id, 'XH'),
        visit(map.id, 'AQ'),
        visit(map.id, 'XN'),
      ],
    });
    expect(await countCountriesColouredIn()).toBe(before + 3);
  });
});

describe('GET /api/community', () => {
  it('says nothing below the minimum, for anyone, and browsers and the CDN keep it an hour', async () => {
    expect(await countCountriesColouredIn()).toBeLessThan(COMMUNITY_COUNT_MIN);
    const res = await anon().get('/api/community');
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ countriesColouredIn: null });
    expect(res.headers['cache-control']).toBe(REFERENCE_CACHE_CONTROL);
    expect(res.headers.vary).toMatch(/Origin/);
  });

  it('shows the count from the minimum up, and counts again only after an hour', async () => {
    const codes = (
      await prisma.country.findMany({ where: { kind: 'COUNTRY' }, select: { code: true }, orderBy: { code: 'asc' }, take: 200 })
    ).map((c) => c.code);
    // Maps of their own, filled until the site has exactly COMMUNITY_COUNT_MIN coloured in
    let missing = COMMUNITY_COUNT_MIN - (await countCountriesColouredIn());
    for (let i = 0; missing > 0; i += 1) {
      const map = await defaultMapOf((await signUp(`Colourer ${i}`)).agent);
      const some = codes.slice(0, Math.min(missing, codes.length));
      await prisma.countryVisit.createMany({ data: some.map((code) => visit(map.id, code)) });
      missing -= some.length;
    }
    expect(await countCountriesColouredIn()).toBe(COMMUNITY_COUNT_MIN);

    const res = await anon().get('/api/community');
    expect(data(res)).toEqual({ countriesColouredIn: COMMUNITY_COUNT_MIN });

    // One more: the hour's count stands until the hour is up
    const map = await defaultMapOf((await signUp('One more')).agent);
    await prisma.countryVisit.create({ data: visit(map.id, 'IT') });
    expect(data(await anon().get('/api/community'))).toEqual({ countriesColouredIn: COMMUNITY_COUNT_MIN });
    expect(await communityCounts(new Date(Date.now() + HOUR_MS - 60 * 1000))).toEqual({ countriesColouredIn: COMMUNITY_COUNT_MIN });
    expect(await communityCounts(new Date(Date.now() + HOUR_MS + 60 * 1000))).toEqual({ countriesColouredIn: COMMUNITY_COUNT_MIN + 1 });
  });
});
