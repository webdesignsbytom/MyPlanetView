// Give a month, get a month (docs/API.md "Give a month, get a month"; 21 Nov 2026): a member's
// own code for inviting friends, and what it has brought them.
import { DOMAINS, sendDataResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createBillingEvent } from '../event/travelUtils.js';
import { FRIEND_TRIAL_DAYS } from '../utils/promoCodes.js';
import { REFERRAL_REWARDS_PER_YEAR, referralTotals } from '../utils/referrals.js';
import { countFriendsWaiting, countReferralSignUps, findReferralCode, findReferralRewards } from '../domain/referrals.js';
import { rewardsDueBefore } from '../utils/planRefunds.js';
import { ensureReferralCode } from '../services/billing/referrals.js';
import { handler } from './helpers/travel.js';

const D = DOMAINS.billing;

/**
 * The member's invite: their code (null until they ask for one), friends who joined with it
 * (verified, or paid), friends who've paid (each a reward, or a month on its way), the months
 * earned, on their way (`monthsWaiting`: friends still in their first payment's 14 days, 28 Dec
 * 2026) and still to earn this year. The browser makes the link (its own address, so a test site's link is the test site's).
 */
async function referralView(userId, code) {
  const [rewards, friendsJoined, monthsWaiting] = await Promise.all([
    findReferralRewards(userId),
    code ? countReferralSignUps(code.id) : 0,
    code ? countFriendsWaiting(code.id, rewardsDueBefore()) : 0,
  ]);
  return {
    code: code?.code ?? null,
    friendDays: FRIEND_TRIAL_DAYS,
    perYear: REFERRAL_REWARDS_PER_YEAR,
    friendsJoined,
    friendsPaid: rewards.length + monthsWaiting,
    monthsWaiting,
    ...referralTotals(rewards),
  };
}

// GET /api/users/referral
export const getReferralHandler = handler(D, 'Get referral', async (req, res) =>
  sendDataResponse(res, 200, { referral: await referralView(req.user.id, await findReferralCode(req.user.id)) }),
);

// POST /api/users/referral: the member's code, made now if they have none (a verified address)
export const createReferralHandler = handler(D, 'Create referral code', async (req, res) => {
  const had = await findReferralCode(req.user.id);
  const code = had ?? (await ensureReferralCode(req.user));
  if (!had) logEvent(createBillingEvent({ user: req.user, action: 'Referral Code Create Success', id: code.id, statusCode: 201 }));
  return sendDataResponse(res, had ? 200 : 201, { referral: await referralView(req.user.id, code) });
});
