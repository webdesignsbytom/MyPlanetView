// The community counts (docs/API.md "Community counts"): public, a read, not logged
import { DOMAINS, sendDataResponse } from '../utils/responses/responses.js';
import { communityCounts } from '../services/community.js';
import { REFERENCE_CACHE_CONTROL } from './places.js';
import { handler } from './helpers/travel.js';

// GET /api/community (anyone): `{ countriesColouredIn: number | null }`. The same for everyone
// and kept an hour, so browsers and Vercel's CDN keep it an hour too, as the reference data
// (one copy per Origin, as the reply carries the caller's CORS header).
export const getCommunityHandler = handler(DOMAINS.community, 'Get community counts', async (req, res) => {
  const counts = await communityCounts();
  res.set('Cache-Control', REFERENCE_CACHE_CONTROL);
  res.vary('Origin');
  return sendDataResponse(res, 200, counts);
});
