import { prisma } from '../prisma.js';
import { TRIAL_NOTICE_DAYS, TRIAL_REASON } from '../utils/trials.js';

// Free trials (docs/API.md "Free trials"): one per plan per account, each a complimentary
// membership (utils/trials.js).

const TRIAL_SELECT = {
  id: true,
  plan: true,
  startedAt: true,
  endsAt: true,
  grantId: true,
  weekNoticeAt: true,
  dayNoticeAt: true,
  grant: { select: { startsAt: true, endsAt: true } },
};

const DAY_MS = 24 * 60 * 60 * 1000;

/** Every trial an account has had, oldest first, each with its membership's dates. */
export const findTrialsForUser = (userId) =>
  prisma.planTrial.findMany({ where: { userId }, select: TRIAL_SELECT, orderBy: { startedAt: 'asc' } });

/**
 * Start a trial: its membership, then the trial pointing at it, in one transaction. A second
 * trial of the same plan (two clicks at once, or a plan tried before) hits the unique key, and
 * nothing is kept. -> the trial, or null when the account has had one of this plan
 */
export async function startTrialInDB({ userId, plan, now, endsAt }) {
  try {
    return await prisma.$transaction(async (tx) => {
      const grant = await tx.planGrant.create({
        data: { userId, plan, startsAt: now, endsAt, reason: TRIAL_REASON },
        select: { id: true },
      });
      return tx.planTrial.create({ data: { userId, plan, startedAt: now, endsAt, grantId: grant.id }, select: TRIAL_SELECT });
    });
  } catch (err) {
    if (err?.code === 'P2002') return null;
    throw err;
  }
}

/**
 * The trials that may be due a reminder (utils/trials.js trialNoticeDue): ending in the next 7
 * days, the last reminder not sent, the membership still in force, on a verified, active
 * account; with the account's address, name and subscription, soonest first.
 */
export const findTrialNoticeCandidates = (now = new Date()) =>
  prisma.planTrial.findMany({
    where: {
      dayNoticeAt: null,
      endsAt: { gt: now, lte: new Date(now.getTime() + TRIAL_NOTICE_DAYS.week * DAY_MS) },
      grant: { endsAt: { gt: now } },
      user: { emailVerified: true, isActive: true },
    },
    select: {
      ...TRIAL_SELECT,
      userId: true,
      user: { select: { email: true, name: true, subscription: { select: { plan: true, status: true } } } },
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
