// A paid plan picked on the Pricing page before signing up (25 Dec 2026, the user's wish: pick a
// plan straight after sign-up and go on to pay): carried to the sign-up page as `?plan=business`
// or `?plan=first-class`, then on to the plan page after it, which names it. Pure.
import {
  ACCOUNT_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  CHALLENGES_PAGE_URL,
  MAP_PAGE_URL,
  PASSPORT_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  SIGN_UP_PAGE_URL,
  TRIPS_PAGE_URL,
  VS_PAGE_URL,
  WELCOME_PAGE_URL,
  WELCOME_PLAN_PAGE_URL,
} from '@/utils/constants/routes';
import { hasSubscription } from '@/utils/plans/billing';

const SLUGS = Object.freeze({ REGULAR: 'business', PREMIUM: 'first-class' });

const withPlan = (path, planId) => (SLUGS[planId] ? `${path}?plan=${SLUGS[planId]}` : path);

/** The sign-up page, carrying a paid plan picked on the way (Economy, or none, carries nothing). */
export const signUpPath = (planId) => withPlan(SIGN_UP_PAGE_URL, planId);

/** The plan page after sign-up, naming the plan picked before it. */
export const welcomePlanPath = (planId) => withPlan(WELCOME_PLAN_PAGE_URL, planId);

/** The plan id an address's `?plan=` names (REGULAR or PREMIUM), or null. */
export function pickedPlanInSearch(search) {
  const slug = new URLSearchParams(search || '').get('plan');
  return Object.keys(SLUGS).find((planId) => SLUGS[planId] === slug) ?? null;
}

// The site's own pages a sign-in guard sends people back to (the login page passes it on to the
// sign-up form). A new account has nothing in them yet, so the plan page and the map's setup come
// first. Any other page it came from, it came for something (a gift, the shop, a sent trip, a
// challenge's or Vs mode's join link…) and goes back to.
const SET_UP_FIRST = Object.freeze([
  MAP_PAGE_URL,
  ACCOUNT_PAGE_URL,
  WELCOME_PAGE_URL,
  WELCOME_PLAN_PAGE_URL,
  PASSPORT_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  TRIPS_PAGE_URL,
  CHALLENGES_PAGE_URL,
  VS_PAGE_URL,
]);

/**
 * Where a new account goes from the sign-up form (an invite's own page aside): back to `returnTo`
 * (where it came from, if anywhere) when it came for something there, else the plan page, naming
 * a plan picked on the Pricing page (`search`, the sign-up page's address).
 */
export function afterSignUpPath(returnTo, search) {
  const page = typeof returnTo === 'string' ? returnTo.split(/[?#]/)[0] : '';
  if (page.startsWith('/') && !SET_UP_FIRST.includes(page)) return returnTo;
  return welcomePlanPath(pickedPlanInSearch(search));
}

/**
 * Whether the plan page has anything to ask (GET /billing): Economy, with payments set up and no
 * subscription. An account on a plan already (a code's plan for life, a gift) goes straight on.
 */
export const needsPlanChoice = (billing) =>
  Boolean(billing?.paymentsEnabled) && billing.plan === 'FREE' && !hasSubscription(billing);
