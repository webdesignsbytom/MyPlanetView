// Promo codes (docs/API.md, "Promo codes"): their format, whether one can still be used,
// what each gives (the creators' codes: the first two months free; a member's invite code:
// the first month free; the user's own: a paid plan for life), and what an admin may set. Pure.
import { normalizeEmail, sanitizeText } from './sanitize.js';
import { parseDateTime } from './travelValidation.js';
import { PAID_PLAN_IDS } from './constants/plans.js';
import { DAY_MS } from './time.js';

export const PROMO_CODE_PATTERN = /^[A-Z0-9]{3,24}$/;
export const PROMO_LABEL_MAX = 120;
export const PROMO_MAX_USES_MAX = 1_000_000;

// A code's free days on the paid plan the follower chooses, as a Stripe trial on their first
// paid Checkout, with a card (Stripe charges from then on unless they cancel first). A
// creator's code (an admin's, no `ownerId`) gives two months (the user's decision, 9 Dec 2026:
// once every account could try a plan free for 30 days, a creator's month gave nothing more); a
// member's invite code ("Give a month, get a month") the first month, as before (16 Nov 2026).
// The client copies them.
export const CREATOR_TRIAL_DAYS = 60;
export const FRIEND_TRIAL_DAYS = 30;

// The user's own codes (17 Nov 2026): a code made with `freePlan` (Business or First Class,
// chosen when it's made) gives the account that signs up with it that plan for life, as a
// complimentary membership ending in FOR_LIFE_ENDS_AT, so every rule that reads memberships
// works unchanged, and an admin can still end it. No free month on top. Sign-up only.
export const FREE_PLAN_IDS = PAID_PLAN_IDS;
export const FOR_LIFE_ENDS_AT = new Date('9999-12-31T00:00:00.000Z');

// A code's uses (for `maxUses`) are the accounts that signed up with it and verified their
// address, plus unverified ones made in the last day, which may still verify: never-verified
// throwaway sign-ups stop holding a code after that (19 Nov 2026, the audit)
export const PROMO_UNVERIFIED_HOLD_MS = DAY_MS;

/** Does a membership ending at `endsAt` last for life? (The client shows "for life".) */
export const isForLife = (endsAt) => Boolean(endsAt) && new Date(endsAt).getTime() >= FOR_LIFE_ENDS_AT.getTime();

/** What someone typed ("sam-travels ", "SamTravels") as stored (SAMTRAVELS), or null. */
export function normalisePromoCode(value) {
  if (typeof value !== 'string') return null;
  const code = value.trim().toUpperCase().replace(/[\s-]+/g, '');
  return PROMO_CODE_PATTERN.test(code) ? code : null;
}

/** Can a new account still sign up with it? `uses`: accounts that already have. */
export const promoCodeUsable = (promo, { uses, now = new Date() }) =>
  Boolean(promo) &&
  promo.active &&
  (!promo.endsAt || new Date(promo.endsAt).getTime() > now.getTime()) &&
  (promo.maxUses == null || uses < promo.maxUses);

/**
 * The free days a code gives: CREATOR_TRIAL_DAYS for a creator's code, FRIEND_TRIAL_DAYS for a
 * member's invite code (`ownerId`), none for a code that gives a plan for life (`freePlan`).
 */
export const codeTrialDays = (promo) => (!promo || promo.freePlan ? 0 : promo.ownerId ? FRIEND_TRIAL_DAYS : CREATOR_TRIAL_DAYS);

/**
 * The free days a Checkout for `plan` gets: the code's (codeTrialDays) when the account signed
 * up with one (`profile.promoCode`) and hasn't had its free days (`promoTrialUsedAt`), and the
 * plan is a paid one (extra maps alone get none); else 0. The account keeps its free days if
 * the code is turned off later. Checkout itself already needs no live subscription. A code
 * that gives a plan for life (`freePlan`) gives no free days: the account has the plan.
 */
export const promoTrialDays = (profile, plan) =>
  profile?.promoCode && !profile.promoTrialUsedAt && PAID_PLAN_IDS.includes(plan) ? codeTrialDays(profile.promoCode) : 0;

/**
 * An admin's new code (`existing` absent) or change (`existing` is the stored row; the
 * code itself never changes, as it's printed in people's posts, and nor does what it gives,
 * `freePlan`, as people signed up for it). `creatorEmail`: the creator's own account, by its
 * address (docs/API.md "Creator payouts"), or null to clear it; never on a code for life, which
 * earns no bounties. It comes back as `data.creatorEmail` for the caller to find the account.
 * -> `{ ok: true, data }`, or `{ ok: false, message }` (a key of EVENT_MESSAGES)
 */
export function parsePromoCodeInput(body, { existing = null } = {}) {
  if (!body || typeof body !== 'object') return { ok: false, message: 'promoCodeDetailsInvalid' };
  const data = {};
  if (!existing) {
    const code = normalisePromoCode(body.code);
    if (!code) return { ok: false, message: 'promoCodeFormat' };
    data.code = code;
    // What it gives, set once: a paid plan for life, or (null, left out) the first two months free
    if (body.freePlan !== undefined && body.freePlan !== null) {
      if (!FREE_PLAN_IDS.includes(body.freePlan)) return { ok: false, message: 'promoCodeDetailsInvalid' };
      data.freePlan = body.freePlan;
    }
  } else if (body.code !== undefined || body.freePlan !== undefined) {
    return { ok: false, message: 'promoCodeDetailsInvalid' };
  }

  if (body.label !== undefined || !existing) {
    const label = sanitizeText(body.label, { maxLength: PROMO_LABEL_MAX });
    if (!label) return { ok: false, message: 'promoCodeDetailsInvalid' };
    data.label = label;
  }

  if (body.active !== undefined) {
    if (typeof body.active !== 'boolean') return { ok: false, message: 'promoCodeDetailsInvalid' };
    data.active = body.active;
  }
  if (body.maxUses !== undefined) {
    const max = body.maxUses;
    if (max !== null && (!Number.isInteger(max) || max < 1 || max > PROMO_MAX_USES_MAX)) {
      return { ok: false, message: 'promoCodeDetailsInvalid' };
    }
    data.maxUses = max;
  }
  if (body.endsAt !== undefined) {
    const endsAt = parseDateTime(body.endsAt);
    if (!endsAt.ok) return { ok: false, message: 'promoCodeDetailsInvalid' };
    data.endsAt = endsAt.value;
  }
  if (body.creatorEmail !== undefined) {
    const forLife = existing ? existing.freePlan : data.freePlan;
    if (body.creatorEmail === null || body.creatorEmail === '') data.creatorEmail = null;
    else if (forLife) return { ok: false, message: 'promoCodeDetailsInvalid' };
    else {
      const email = normalizeEmail(body.creatorEmail);
      if (!email) return { ok: false, message: 'promoCodeCreatorEmail' };
      data.creatorEmail = email;
    }
  }
  return { ok: true, data };
}
