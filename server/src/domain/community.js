import { prisma } from '../prisma.js';
import { LIVE_MAP } from './maps.js';

// The counts the public pages show (docs/API.md "Community counts"; utils/communityCounts.js).

/**
 * Countries coloured in across every map: each map's places visited or lived in that are
 * countries, the UK's nations among them (a split map's England is coloured in on its own);
 * never a region (it colours its country in too), Antarctica or a pole, or a place only wanted.
 * One count over the visits joined to the countries' small table, once an hour.
 */
export const countCountriesColouredIn = () =>
  prisma.countryVisit.count({
    where: { status: { in: ['VISITED', 'LIVED'] }, country: { kind: { in: ['COUNTRY', 'NATION'] } }, map: LIVE_MAP },
  });
