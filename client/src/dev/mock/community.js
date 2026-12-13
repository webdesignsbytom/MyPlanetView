// Mock mode only. The community counts (docs/API.md "Community counts"): the server's count over
// the store (server/src/domain/community.js: countries and the UK's nations visited or lived in)
// and its rule (server/src/utils/communityCounts.js, copied here and compared by a test). There's
// no hour's keeping: it's counted on every request.
// Other people's maps are a number, `db.othersColouredIn` (the seed's 48,173, so the line shows);
// a test sets it in this browser instead with localStorage `mpv:mockColouredIn` (the e2e
// fixtures' `colouredIn`).
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { getStoredItem } from '@/utils/functions/safeStorage';
import { getDb } from './store';

export const COMMUNITY_COUNT_MIN = 1000;
export const MOCK_COLOURED_IN_KEY = 'mpv:mockColouredIn';

/** A count as the pages may show it: COMMUNITY_COUNT_MIN or more, else null (the server's). */
export const shownCount = (count) => (Number.isInteger(count) && count >= COMMUNITY_COUNT_MIN ? count : null);

// A visit the server counts: visited or lived in, a country (no kind) or a UK nation
const counted = (visit) => {
  const place = COUNTRY_BY_CODE[visit.countryCode];
  return ['VISITED', 'LIVED'].includes(visit.status) && Boolean(place) && (!place.kind || place.kind === 'NATION');
};

// Other people's: this browser's number for tests, else the store's
function othersColouredIn() {
  const stored = getStoredItem(MOCK_COLOURED_IN_KEY);
  if (stored !== null && Number.isInteger(Number(stored)) && Number(stored) >= 0) return Number(stored);
  return Number.isInteger(getDb().othersColouredIn) ? getDb().othersColouredIn : 0;
}

/** Countries coloured in: other people's and the store's maps'. */
// The maps in the bin colour nothing in (they're kept in db.binnedMaps, out of db.maps)
export const countriesColouredIn = () => {
  const live = new Set(getDb().maps.map((m) => m.id));
  return othersColouredIn() + (getDb().visits || []).filter((v) => counted(v) && live.has(v.mapId)).length;
};

/** GET /api/community */
export const communityView = () => ({ countriesColouredIn: shownCount(countriesColouredIn()) });
