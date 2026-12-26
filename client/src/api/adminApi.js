// The admin pages' own reads (docs/API.md, "Admin"): the overview of the site, gifts by code,
// referral rewards, and sign-ups by source. Each function returns the payload
// (`res.data.data`); errors keep the client's `friendlyMessage`.
import client from './client';
import { ADMIN_GIFTS_API, ADMIN_OVERVIEW_API, ADMIN_PRICE_NUMBERS_API, ADMIN_REFERRALS_API, ADMIN_SIGNUP_SOURCES_API } from '@/utils/constants/apiRoutes';

const data = (promise) => promise.then((res) => res.data?.data ?? {});

/** -> `{ overview }`: accounts, maps, photos, storage, members, gifts, referrals, new feedback, the daily jobs */
export const getAdminOverview = () => data(client.get(ADMIN_OVERVIEW_API));

/** `{ code }` (optional) -> `{ gifts }`: the gift with that code, or the 30 bought last */
export function getAdminGifts({ code } = {}) {
  const typed = typeof code === 'string' ? code.trim() : '';
  return data(client.get(typed ? `${ADMIN_GIFTS_API}?code=${encodeURIComponent(typed)}` : ADMIN_GIFTS_API));
}

/** -> `{ rewards }`: the 50 newest referral rewards */
export const getAdminReferrals = () => data(client.get(ADMIN_REFERRALS_API));

/** -> `{ signupSources: { sources: [{ source, recent, allTime }], totals } }`: each step's counts (docs/API.md "Where sign-ups come from") */
export const getAdminSignupSources = () => data(client.get(ADMIN_SIGNUP_SOURCES_API));

/**
 * -> `{ priceNumbers: { members, trials: { recent, allTime }, months, leavingAim } }`: the paying
 * members, how free trials ended and the last 12 months (docs/history/HISTORY.md job 21)
 */
export const getAdminPriceNumbers = () => data(client.get(ADMIN_PRICE_NUMBERS_API));
