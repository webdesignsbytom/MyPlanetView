import { prisma } from '../prisma.js';

// Each Stripe subscription's own record (docs/history/HISTORY.md job 21): its start, first payment and end,
// for the admin overview's month-by-month numbers (utils/priceNumbers.js).

const RUN_SELECT = { id: true, userId: true, plan: true, interval: true, startedAt: true, paidAt: true, chargedAt: true, endedAt: true };

/** A subscription's record by Stripe's id, or null. */
export const findSubscriptionRun = (stripeSubscriptionId) =>
  prisma.subscriptionRun.findUnique({ where: { stripeSubscriptionId }, select: RUN_SELECT });

/** Whether one of the account's subscriptions was ever paid for on Business or First Class. */
export async function hasPaidRunInDB(userId) {
  // No account, no filter (`userId: undefined` would match every row)
  if (!userId) return false;
  const run = await prisma.subscriptionRun.findFirst({ where: { userId, paidAt: { not: null } }, select: { id: true } });
  return Boolean(run);
}

/**
 * Write a subscription's record: made with `create` the first time (its account and start),
 * `fields` written every time (utils/priceNumbers.js runAfterEvent). -> the record, or null when
 * another event made it at the same moment (the next event writes it)
 */
export async function saveSubscriptionRunInDB({ stripeSubscriptionId, userId, startedAt }, fields) {
  try {
    return await prisma.subscriptionRun.upsert({
      where: { stripeSubscriptionId },
      create: { stripeSubscriptionId, userId, startedAt, ...fields },
      update: fields,
      select: RUN_SELECT,
    });
  } catch (err) {
    if (err?.code === 'P2002') return null;
    throw err;
  }
}

/** A subscription ended now (its account deleted): its record ends, once. */
export const endSubscriptionRunInDB = (stripeSubscriptionId, endedAt = new Date()) =>
  prisma.subscriptionRun.updateMany({ where: { stripeSubscriptionId, endedAt: null }, data: { endedAt } });

/** Every subscription that ever paid for a plan, for the months' numbers. */
export const findPaidSubscriptionRuns = (plans) =>
  prisma.subscriptionRun.findMany({
    where: { paidAt: { not: null }, plan: { in: plans } },
    select: { plan: true, interval: true, paidAt: true, endedAt: true },
  });
