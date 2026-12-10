// "Make your own map" for someone looking at a map or trip shared with them (docs/API.md "Where
// sign-ups come from"; 10 Dec 2026, job 3): the small tag, and the card that rises from the foot
// once they've looked around: after three countries opened, a minute on the page, or a
// slideshow's end; once a visit. Never a pop-up on arrival (the user, 7 Dec 2026: "agreed not a
// pop up on arrival but we need a signup / get a free amount of time thing somewhere"). It
// carries the owner's own invite code when the share reply has one (`invite.code`), so the
// person's first month is free "from Charlie", and the owner's too once they pay.
import { SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { PAID_PLAN_IDS, planOf } from '@/utils/constants/plans';
import { FRIEND_TRIAL_DAYS, firstFreeWords, normalisePromoCode } from '@/utils/plans/promoCodes';
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

/** The card comes after this many countries opened on a shared map, */
export const INVITE_AFTER_COUNTRIES = 3;
/** or this long on the page (from when it's drawn), */
export const INVITE_AFTER_MS = 60_000;
// or when a slideshow ends. Then never again in the visit (shown, or "Not now")
const SHOWN_KEY = 'mpv:signUpInvite';

/** The tag's words, on a shared map and a shared trip. */
export const MAKE_YOUR_OWN = 'Make your own travel map, free';

// The pages a shared thing's sign-up link comes from: a shared map or trip, a Vs mode or a
// challenge's join page, an emailed invite's page
export const SIGN_UP_FROM = Object.freeze(['map', 'trip', 'vs', 'challenge', 'invite']);

/**
 * The sign-up page for someone who saw something shared with them (`kind`, one of SIGN_UP_FROM):
 * tagged as our own links are (`utm_source=shared`, `utm_medium` the kind), with the owner's
 * invite code when there is one, which the sign-up form keeps and checks
 * (useRememberPromoCode, PromoCodeField).
 */
export function signUpInvitePath({ kind = 'map', code = null } = {}) {
  const params = new URLSearchParams();
  const promo = normalisePromoCode(code);
  if (promo) params.set('code', promo);
  params.set('utm_source', 'shared');
  params.set('utm_medium', SIGN_UP_FROM.includes(kind) ? kind : 'map');
  return `${SIGN_UP_PAGE_URL}?${params}`;
}

// "Charlie’s", for the card's question
const possessive = (name) => `${name}’s`;

/**
 * The card's words: "Like Charlie’s map?", "Make your own: it’s free and takes a minute.", and
 * with the owner's code "Charlie gives you your first month of Business or First Class free."
 * (the card has the first two alone without one). `from` is the owner's first name, or null.
 */
export function signUpInviteWords({ kind = 'map', from = null, code = null } = {}) {
  const thing = kind === 'trip' ? 'trip' : 'map';
  const name = typeof from === 'string' && from.trim() ? from.trim() : null;
  const lines = ['Make your own: it’s free and takes a minute.'];
  if (name && normalisePromoCode(code)) {
    const plans = PAID_PLAN_IDS.map((id) => planOf(id).name).join(' or ');
    lines.push(`${name} gives you your ${firstFreeWords(FRIEND_TRIAL_DAYS)} of ${plans} free.`);
  }
  return { title: name ? `Like ${possessive(name)} ${thing}?` : `Like this ${thing}?`, lines };
}

/** Whether the card has had its turn this visit (shown, or closed). */
export const signUpInviteSeen = () => getStoredItem(SHOWN_KEY, 'sessionStorage') === '1';

/** Notes that the card has had its turn this visit. */
export const markSignUpInviteSeen = () => setStoredItem(SHOWN_KEY, '1', 'sessionStorage');
