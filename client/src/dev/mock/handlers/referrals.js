// Mock mode only: give a month, get a month (docs/API.md "Give a month, get a month"): the
// test user's own invite code, made when they ask (a verified address: mockAdapter's list),
// and what it has brought. The member's month comes from the Stripe webhook on the server
// when a friend pays; the mock has no Stripe, so its counts are the store's rewards
// (`db.referralRewards`, none to start with) and the friends who signed up with the code.
import { ok, route } from '../mockAdapter';
import { getDb, me, newId, saveStore } from '../store';
import { FRIEND_TRIAL_DAYS } from '@/utils/plans/promoCodes';
import { DAY_MS } from '@/utils/functions/time';
import { friendsWaiting, wasCharged } from '../planRefunds';

const PER_YEAR = 12;
const YEAR_MS = 365 * DAY_MS;
const ALPHABET = '23456789ABCDEFGHJKMNPQRSTVWXYZ';

// As the server's utils/referrals.js referralCodeFor
function referralCodeFor(name) {
  const first = String(name ?? '')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
    .split(/\s+/)[0]
    .toUpperCase()
    .replace(/[^A-Z]/g, '')
    .slice(0, 8);
  const tail = Array.from({ length: 4 }, () => ALPHABET[Math.floor(Math.random() * ALPHABET.length)]).join('');
  return `${first.length >= 2 ? first : 'FRIEND'}${tail}`;
}

const codeOf = (userId) => (getDb().promoCodes || []).find((p) => p.ownerId === userId) || null;
const ownCode = () => codeOf(me().id);

/** A member's own invite code, made the first time it's needed (the server's ensureReferralCode). */
function ensureReferralCode(user) {
  const had = codeOf(user.id);
  if (had) return { promo: had, made: false };
  const db = getDb();
  db.promoCodes = db.promoCodes || [];
  let code = referralCodeFor(user.name);
  while (db.promoCodes.some((p) => p.code === code)) code = referralCodeFor(user.name);
  const promo = { id: newId(), code, label: 'A member’s invite code', active: true, maxUses: null, endsAt: null, freePlan: null, ownerId: user.id, createdById: null, createdAt: new Date().toISOString() };
  db.promoCodes.push(promo);
  return { promo, made: true };
}

/**
 * The invite a share link of `ownerId`'s map or trip carries for someone signed out (the
 * server's services/billing/referrals.js shareLinkInvite; docs/API.md "Where sign-ups come
 * from"): the owner's first name, and their own code while they offer a free month (verified,
 * active, their `offerFreeMonth` not off: only the test user has settings here). -> `{ from,
 * code }`, or null. A code made here is saved at once, though the request is a read.
 */
export function shareLinkInvite(ownerId) {
  const owner = getDb().users.find((u) => u.id === ownerId);
  if (!owner) return null;
  const from = String(owner.name ?? '').trim().split(/\s+/)[0] || null;
  const settings = owner.id === me().id ? getDb().mapSettings : null;
  if (owner.emailVerified === false || owner.isActive === false || settings?.offerFreeMonth === false) return { from, code: null };
  const { promo, made } = ensureReferralCode(owner);
  if (made) saveStore();
  return { from, code: promo.active === false ? null : promo.code };
}

function referralView(code) {
  const db = getDb();
  const rewards = (db.referralRewards || []).filter((r) => r.referrerId === me().id);
  const given = rewards.filter((r) => r.kind !== 'CAPPED');
  const thisYear = given.filter((r) => Date.now() - new Date(r.createdAt).getTime() < YEAR_MS).length;
  const friendIds = code ? db.users.filter((u) => u.promoCodeId === code.id).map((u) => u.id) : [];
  const waiting = friendsWaiting(friendIds, new Set((db.referralRewards || []).map((r) => r.friendId)));
  return {
    code: code?.code ?? null,
    friendDays: FRIEND_TRIAL_DAYS,
    perYear: PER_YEAR,
    // Verified, or went on to pay (unverified is allowed: the plan page pays before the email link)
    friendsJoined: code
      ? db.users.filter((u) => u.promoCodeId === code.id && (u.emailVerified !== false || wasCharged(u.id) || (db.referralRewards || []).some((r) => r.friendId === u.id))).length
      : 0,
    // A friend's month waits out their first payment's 14 days (docs/API.md "Give a month, get a month")
    friendsPaid: rewards.length + waiting,
    monthsWaiting: waiting,
    monthsEarned: given.length,
    monthsLeftThisYear: Math.max(0, PER_YEAR - thisYear),
  };
}

export function registerReferralRoutes() {
  route('GET', '/api/users/referral', () => ok({ referral: referralView(ownCode()) }));

  route('POST', '/api/users/referral', () => {
    const { promo, made } = ensureReferralCode(me());
    return ok({ referral: referralView(promo) }, made ? 201 : 200);
  });
}
