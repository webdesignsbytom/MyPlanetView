// The community counts (docs/API.md, "Community counts"): what members have done on the site,
// for the home and Pricing pages. The same for everyone, so nothing about the visitor is sent
// (no cookies), and asked once a visit: the server counts once an hour anyway. A failed
// request is forgotten, so the next page tries again.
import client from './client';
import { COMMUNITY_API } from '@/utils/constants/apiRoutes';

let asked = null;

/** `{ countriesColouredIn: number | null }` (null until the site has enough to show). */
export function getCommunityCounts() {
  asked ||= client
    .get(COMMUNITY_API, false)
    .then((res) => res.data?.data ?? { countriesColouredIn: null })
    .catch((err) => {
      asked = null;
      throw err;
    });
  return asked;
}

/** Ask afresh next time (the tests). */
export const forgetCommunityCounts = () => {
  asked = null;
};
