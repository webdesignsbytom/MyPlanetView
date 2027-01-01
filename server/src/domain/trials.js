import { prisma } from '../prisma.js';
import { TRIAL_NOTICE_DAYS } from '../utils/trials.js';
import { DAY_MS } from '../utils/time.js';

// Free trials (docs/API.md "Free trials"): one per plan per account, each a Stripe
// subscription in its trial (utils/trials.js). A row records that the plan was tried, and
// when the trial's reminders went.

const TRIAL_SELECT = {
  id: true,
  plan: true,
  startedAt: true,
  endsAt: true,
  weekNoticeAt: true,
  dayNoticeAt: true,
  endedAt: true,
  outcome: true,
};

/** Every trial an account has had, oldest first. */
export const findTrialsForUser = (userId) =>
  prisma.planTrial.findMany({ where: { userId }, select: TRIAL_SELECT, orderBy: { startedAt: 'asc' } });

/**
 * Record a trial Stripe has started (the subscription's events, as often as they come): one
 * row per plan per account, its end kept up to date with Stripe's. -> the row
 */
export async function recordTrialInDB({ userId, plan, startedAt, endsAt }) {
  try {
    return await prisma.planTrial.upsert({
      where: { userId_plan: { userId, plan } },
      create: { userId, plan, startedAt, endsAt },
      update: { endsAt },
      select: TRIAL_SELECT,
    });
  } catch (err) {
    // Two of the subscription's events at once: the other one made the row
    if (err?.code === 'P2002') return null;
    throw err;
  }
}

/**
 * A trial ended (docs/history/HISTORY.md job 21): `outcome` PAID or CANCELLED, once. -> true when written
 */
export async function endTrialInDB({ id, endedAt, outcome }) {
  const { count } = await prisma.planTrial.updateMany({ where: { id, endedAt: null }, data: { endedAt, outcome } });
  return count > 0;
}

/**
 * The trials that may be due a reminder (utils/trials.js trialNoticeDue): ending in the next 7
 * days, the last reminder not sent, on an active account, verified or not (25 Dec 2026: a trial
 * may start straight after sign-up, before the email link is clicked, and whoever gave a card is
 * told before it's charged); with the account's address, name and subscription (whether the trial
 * is still running is the caller's check), soonest first.
 */
export const findTrialNoticeCandidates = (now = new Date()) =>
  prisma.planTrial.findMany({
    where: {
      dayNoticeAt: null,
      endsAt: { gt: now, lte: new Date(now.getTime() + TRIAL_NOTICE_DAYS.week * DAY_MS) },
      user: { isActive: true },
    },
    select: {
      ...TRIAL_SELECT,
      userId: true,
      user: {
        select: {
          email: true,
          name: true,
          subscription: { select: { stripeSubscriptionId: true, plan: true, status: true, interval: true, cancelAtPeriodEnd: true, currentPeriodEnd: true, currency: true } },
          // A founding members' place: its reminder names that price
          foundingPlace: { select: { holdUntil: true, paidAt: true, endedAt: true } },
        },
      },
    },
    orderBy: { endsAt: 'asc' },
  });

/**
 * Claim a trial's reminder before sending it, so two runs never both send it: 'week' only while
 * neither is sent, 'day' while it isn't. -> true when this run claimed it
 */
export async function claimTrialNoticeInDB(trialId, kind, now = new Date()) {
  const where = kind === 'day' ? { id: trialId, dayNoticeAt: null } : { id: trialId, weekNoticeAt: null, dayNoticeAt: null };
  const { count } = await prisma.planTrial.updateMany({ where, data: kind === 'day' ? { dayNoticeAt: now } : { weekNoticeAt: now } });
  return count === 1;
}

/**
 * Give back a claim whose email didn't go (Resend down, or its quota used up), so the next day's
 * run sends it (1 Jan 2027, the bug hunt: it stayed claimed, and the trial could end and charge
 * the card with no reminder). Only this run's claim (`now`), never another's.
 */
export async function releaseTrialNoticeInDB(trialId, kind, now) {
  const field = kind === 'day' ? 'dayNoticeAt' : 'weekNoticeAt';
  await prisma.planTrial.updateMany({ where: { id: trialId, [field]: now }, data: { [field]: null } });
}
