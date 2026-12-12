// Promo codes (docs/API.md, "Promo codes"): the format, as the server's
// utils/promoCodes.js (mock mode uses these too), the words for the offer, and the code
// kept for the visit from a `?code=` link, so it's still there when the person goes on
// to sign up. Plan names come from the plan constants.
import { PAID_PLAN_IDS, planOf } from '@/utils/constants/plans';
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';
import { SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { getStoredItem, removeStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

export const PROMO_CODE_PATTERN = /^[A-Z0-9]{3,24}$/;
export const PROMO_LABEL_MAX = 120;
export const PROMO_MAX_USES_MAX = 1_000_000;

// A code's free days on the paid plan the follower chooses, as a Stripe trial with a card, as
// the server's: a creator's code (no `ownerId`) the first two months (the user's decision, 9 Dec
// 2026, once every account could try a plan free for 30 days), a member's invite code the first month
export const CREATOR_TRIAL_DAYS = 60;
export const FRIEND_TRIAL_DAYS = 30;

/** The free days a code gives, as the server's codeTrialDays: none for a plan for life. */
export const codeTrialDays = (promo) => (!promo || promo.freePlan ? 0 : promo.ownerId ? FRIEND_TRIAL_DAYS : CREATOR_TRIAL_DAYS);

/** A code's free time from the start: "first month", "first two months", else "first 45 days". */
export const firstFreeWords = (days) => (days === 30 ? 'first month' : days === 60 ? 'first two months' : `first ${days} days`);

/** A code's free time on its own: "a free month", "two free months", else "45 free days". */
export const freeTimeWords = (days) => (days === 30 ? 'a free month' : days === 60 ? 'two free months' : `${days} free days`);

// The user's own codes (17 Nov 2026), as the server's: one made with `freePlan` (Business or
// First Class) gives that plan for life once the address is verified, a complimentary membership ending in
// 9999 (isForLife), with no free days
export const FREE_PLAN_IDS = PAID_PLAN_IDS;
// The end a membership for life is given (the server's FOR_LIFE_ENDS_AT)
export const FOR_LIFE_ENDS_AT = new Date('9999-12-31T00:00:00.000Z');

/** Does a membership ending at `endsAt` last for life? As the server's isForLife. */
export const isForLife = (endsAt) => Boolean(endsAt) && new Date(endsAt).getTime() >= FOR_LIFE_ENDS_AT.getTime();

/** What a code gives, for the admin's choice when making one ('' is the usual two free months). */
export const PROMO_OFFER_CHOICES = [
  { value: '', label: 'The first two months free (the usual offer)' },
  ...FREE_PLAN_IDS.map((id) => ({ value: id, label: `${planOf(id).name}, free for life` })),
];

// "Business or First Class"
const PAID_PLAN_NAMES = PAID_PLAN_IDS.map((id) => planOf(id).name).join(' or ');

// The server's EVENT_MESSAGES.promoCodeInvalid, word for word (its 404 and 400 say it)
export const PROMO_CODE_INVALID = "That code isn't valid. Check it, or sign up without one.";

/** What someone typed ("sam-travels ", "SamTravels") as stored (SAMTRAVELS), or null. */
export function normalisePromoCode(value) {
  if (typeof value !== 'string') return null;
  const code = value.trim().toUpperCase().replace(/[\s-]+/g, '');
  return PROMO_CODE_PATTERN.test(code) ? code : null;
}

/** The creators' followers' offer in a few words, for the admin page. */
export const PROMO_OFFER_WORDS = `First two months free on ${PAID_PLAN_NAMES} (${CREATOR_TRIAL_DAYS} days, with a card)`;

/** What a code gives in a few words, for the admin page: its plan for life, or the two free months. */
export const promoOfferWords = (promo) => (promo?.freePlan ? `${planOf(promo.freePlan).name}, free for life, once their email is verified` : PROMO_OFFER_WORDS);

/**
 * What a usable code gives, for the sign-up form: the check's `trialDays` (a creator's 60, a
 * member's 30). A member's invite code (docs/API.md "Give a month, get a month") says who it's
 * from: `fromFriend`, their first name.
 */
export const promoOfferText = ({ code, freePlan, fromFriend = null, trialDays }) => {
  if (freePlan) return `${code}: ${planOf(freePlan).name} is yours, free for life. It starts once you’ve verified your email address.`;
  const days = trialDays || (fromFriend ? FRIEND_TRIAL_DAYS : CREATOR_TRIAL_DAYS);
  return `${fromFriend ? `${fromFriend} invited you` : code}: your ${firstFreeWords(days)} of ${PAID_PLAN_NAMES} ${days === 30 ? 'is' : 'are'} free. Choose one on your account page once your email is verified. Stripe asks for a card, and nothing is charged for ${days} days.`;
};

/** A member's invite link: the sign-up page on this site, with their code filled in. */
export const inviteLinkFor = (code, origin) => `${origin}${SIGN_UP_PAGE_URL}?code=${encodeURIComponent(code)}`;

/** The account page's offer: `promoTrial` is GET /billing's `{ code, days }`. */
export const promoTrialText = (promoTrial) =>
  `Your code ${promoTrial.code} makes your ${firstFreeWords(promoTrial.days)} free on ${PAID_PLAN_NAMES}. Checkout asks for a card; nothing is charged for ${promoTrial.days} days, and if you cancel before then you pay nothing.`;

/** The link a creator shares: the sign-up page with their code filled in. */
export const promoSignUpLink = (code) => `${FULL_BUSINESS_URL}${SIGN_UP_PAGE_URL}?code=${encodeURIComponent(code)}`;

// Where creators post their link (job 4, 9 Dec 2026, the user's choice: the sign-up page, one
// link per platform). Each is tagged, so analytics says which platform brought a visitor; the
// tags never hold the code, as analytics never gets codes (utils/analytics/privacy.js keeps only
// the utm_ parameters). Each creator's own numbers are on the promo codes page.
// `place`: the words after "a link for"
export const CREATOR_PLATFORMS = Object.freeze([
  { id: 'tiktok', name: 'TikTok', place: 'TikTok' },
  { id: 'instagram', name: 'Instagram', place: 'Instagram' },
  { id: 'youtube', name: 'YouTube', place: 'YouTube' },
  { id: 'other', name: 'Anywhere else', place: 'anywhere else' },
]);

/** A creator's link for one platform: `/sign-up?code=CODE&utm_source=creator&utm_medium=tiktok`. */
export const creatorLink = (code, platform) =>
  `${promoSignUpLink(code)}&utm_source=creator&utm_medium=${encodeURIComponent(platform)}`;

/** Every platform's link for a code: `[{ id, name, url }]`. */
export const creatorLinks = (code) => CREATOR_PLATFORMS.map((platform) => ({ ...platform, url: creatorLink(code, platform.id) }));

// The code from a `?code=` link, for this visit (the tab) only
const PROMO_CODE_KEY = 'mpv:promoCode';

/** `?code=` in an address's query string, as typed (null when absent or empty). */
export function promoCodeInSearch(search) {
  const value = new URLSearchParams(search || '').get('code');
  return value && value.trim() ? value.trim().slice(0, 64) : null;
}

export const rememberPromoCode = (code) => setStoredItem(PROMO_CODE_KEY, code, 'sessionStorage');
export const rememberedPromoCode = () => getStoredItem(PROMO_CODE_KEY, 'sessionStorage');
export const forgetPromoCode = () => removeStoredItem(PROMO_CODE_KEY, 'sessionStorage');
