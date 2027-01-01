import { prisma } from '../prisma.js';
import { LIVE_MAP } from './maps.js';
import { DAY_MS } from '../utils/time.js';
import { ENDED_STATUSES } from '../utils/stripeState.js';

// Plans and payments: the Stripe subscription, complimentary grants, webhook events,
// and what the plan rules need (utils/plans.js, utils/mapSlots.js).

const SUBSCRIPTION_SELECT = {
  userId: true,
  stripeCustomerId: true,
  stripeSubscriptionId: true,
  plan: true,
  interval: true,
  status: true,
  extraMaps: true,
  currentPeriodEnd: true,
  cancelAtPeriodEnd: true,
  currency: true,
  stoppedByDeactivation: true,
};

const GRANT_SELECT = { id: true, plan: true, startsAt: true, endsAt: true, extraMaps: true, reason: true, grantedById: true, createdAt: true };

// What decides which maps are active
const SLOT_MAP_SELECT = { id: true, isDefault: true, createdAt: true, graceUntil: true, upgradedAt: true };

const grantsInForce = (now) => ({ startsAt: { lte: now }, endsAt: { gt: now } });

/**
 * A user's plan inputs: their subscription, grants in force and owned maps, read side by
 * side. -> `{ subscription, grants, maps }`
 */
/** A map's grace date from an earlier transfer (null when it never had one). */
export const findMapGraceUntil = async (mapId) =>
  (await prisma.travelMap.findUnique({ where: { id: mapId }, select: { graceUntil: true } }))?.graceUntil ?? null;

export const findPlanInputsForUser = async (userId, now = new Date()) => {
  const [subscription, grants, maps] = await Promise.all([
    prisma.subscription.findUnique({ where: { userId }, select: SUBSCRIPTION_SELECT }),
    prisma.planGrant.findMany({ where: { userId, ...grantsInForce(now) }, select: GRANT_SELECT }),
    // A map in the bin takes no slot (docs/API.md "Deleting a map")
    prisma.travelMap.findMany({ where: { ownerId: userId, ...LIVE_MAP }, select: SLOT_MAP_SELECT, orderBy: { createdAt: 'asc' } }),
  ]);
  return { subscription, grants, maps };
};

/**
 * The same for a map's owner, found through the map (flat relation filters side by side,
 * so it's one round trip and needs no owner id). -> `{ ownerId, subscription, grants, maps }`,
 * or null when the map doesn't exist
 */
export const findPlanInputsForMap = async (mapId, now = new Date()) => {
  const ownerOf = { ownedMaps: { some: { id: mapId } } };
  const [map, subscription, grants, maps] = await Promise.all([
    prisma.travelMap.findUnique({ where: { id: mapId }, select: { ownerId: true } }),
    prisma.subscription.findFirst({ where: { user: ownerOf }, select: SUBSCRIPTION_SELECT }),
    prisma.planGrant.findMany({ where: { user: ownerOf, ...grantsInForce(now) }, select: GRANT_SELECT }),
    prisma.travelMap.findMany({ where: { owner: ownerOf, ...LIVE_MAP }, select: SLOT_MAP_SELECT, orderBy: { createdAt: 'asc' } }),
  ]);
  return map && { ownerId: map.ownerId, subscription, grants, maps };
};

// Subscription

export const findSubscription = (userId) =>
  prisma.subscription.findUnique({ where: { userId }, select: SUBSCRIPTION_SELECT });

export const findSubscriptionByCustomer = (stripeCustomerId) =>
  prisma.subscription.findUnique({ where: { stripeCustomerId }, select: SUBSCRIPTION_SELECT });

/**
 * Link a Stripe customer (and subscription, when known) to a user: from checkout, or
 * the first subscription event. A user has one row; a newer customer replaces the old id. (A
 * new subscription replacing an old one goes through linkNewSubscriptionInDB.)
 */
export const linkStripeCustomer = ({ userId, stripeCustomerId, stripeSubscriptionId }) =>
  prisma.subscription.upsert({
    where: { userId },
    create: { userId, stripeCustomerId, stripeSubscriptionId: stripeSubscriptionId ?? null },
    update: { stripeCustomerId, ...(stripeSubscriptionId ? { stripeSubscriptionId } : {}) },
    select: SUBSCRIPTION_SELECT,
  });

/**
 * Point the account's row at a new subscription (checkout.session.completed), clearing the old
 * one's status, but only while the row hasn't recorded it yet: the subscription's own event may
 * have saved it, with its status, a moment after the caller read the row, and that's never undone
 * (31 Dec 2026, the bug hunt: a new member's plan was wiped as they paid). An account with no row
 * gets one. -> true when this call changed or made the row
 */
export async function linkNewSubscriptionInDB({ userId, stripeCustomerId, stripeSubscriptionId }) {
  const { count } = await prisma.subscription.updateMany({
    // A null id never equals anything in SQL, so it's asked for on its own
    where: { userId, OR: [{ stripeSubscriptionId: null }, { stripeSubscriptionId: { not: stripeSubscriptionId } }] },
    data: { stripeCustomerId, stripeSubscriptionId, status: null },
  });
  if (count) return true;
  if (await prisma.subscription.findUnique({ where: { userId }, select: { userId: true } })) return false;
  await prisma.subscription.create({ data: { userId, stripeCustomerId, stripeSubscriptionId } });
  return true;
}

/**
 * Give the account this newly made Stripe customer, unless it has one already: two Checkouts
 * at once each make one, and only the first to get here is kept (19 Nov 2026, the audit).
 * -> the customer id the account has now: this one, or the other request's
 */
export async function claimStripeCustomer({ userId, stripeCustomerId }) {
  // A row always has its customer (the column is required), so an account with none has no
  // row: the first request to make one wins, and the other reads it
  try {
    await prisma.subscription.create({ data: { userId, stripeCustomerId } });
    return stripeCustomerId;
  } catch (err) {
    if (err?.code !== 'P2002') throw err;
  }
  const row = await prisma.subscription.findUnique({ where: { userId }, select: { stripeCustomerId: true } });
  return row?.stripeCustomerId ?? stripeCustomerId;
}

/** Write what Stripe says a subscription is now (its customer must already be this user's). */
export const saveSubscriptionState = (userId, state) =>
  prisma.subscription.update({ where: { userId }, data: state, select: SUBSCRIPTION_SELECT });

/** Note (or clear) that a deactivation has this account's renewal stopped (services/billing/deactivationRenewal.js). */
export const setStoppedByDeactivationInDB = (userId, stopped) =>
  prisma.subscription.updateMany({ where: { userId }, data: { stoppedByDeactivation: stopped } });

/**
 * The renewals the daily clean-up settles (services/billing/deactivationRenewal.js): accounts
 * deactivated after `since` (still in their days) whose plan still renews, found by the user's
 * `deactivatedAt` index; and accounts active again whose renewal a deactivation stopped, by the
 * subscription's own index. -> `{ toStop, toResume }`, user ids
 */
export async function findRenewalsToSettleInDB({ since, take = 20 }) {
  const [toStop, toResume] = await Promise.all([
    prisma.user.findMany({
      where: {
        isActive: false,
        deactivatedAt: { gt: since },
        subscription: {
          is: { stoppedByDeactivation: false, cancelAtPeriodEnd: false, stripeSubscriptionId: { not: null }, status: { notIn: [...ENDED_STATUSES] } },
        },
      },
      orderBy: [{ deactivatedAt: 'asc' }, { id: 'asc' }],
      take,
      select: { id: true },
    }),
    prisma.subscription.findMany({
      where: { stoppedByDeactivation: true, user: { isActive: true } },
      orderBy: { userId: 'asc' },
      take,
      select: { userId: true },
    }),
  ]);
  return { toStop: toStop.map((user) => user.id), toResume: toResume.map((row) => row.userId) };
}

// Grants (complimentary memberships)

/** A user's grants in force at `now` (their plan and their given extra maps). */
export const findGrantsInForce = (userId, now = new Date()) =>
  prisma.planGrant.findMany({ where: { userId, ...grantsInForce(now) }, select: GRANT_SELECT });

/**
 * Accounts paying for extra maps whose membership, gift or reward began or ended between `since`
 * and `now` (services/billing/extraMapsPrice.js: their extra maps' price follows). -> ids
 */
export async function findExtraMapPayersWithPlanChangesInDB({ since, now = new Date(), take = 500 }) {
  const rows = await prisma.planGrant.findMany({
    where: {
      OR: [{ startsAt: { gte: since, lte: now } }, { endsAt: { gte: since, lte: now } }],
      user: { subscription: { is: { extraMaps: { gt: 0 } } } },
    },
    select: { userId: true },
    distinct: ['userId'],
    take,
  });
  return rows.map((row) => row.userId);
}

export const findGrantsForUser = (userId) =>
  prisma.planGrant.findMany({ where: { userId }, select: GRANT_SELECT, orderBy: { createdAt: 'desc' } });

export const createGrantInDB = (data) => prisma.planGrant.create({ data, select: GRANT_SELECT });

export const findGrant = (grantId) => prisma.planGrant.findUnique({ where: { id: grantId }, select: { ...GRANT_SELECT, userId: true } });

/** End a grant now (if it hasn't ended already); a grant that hasn't started ends before it starts. */
export const endGrantInDB = (grantId, now = new Date()) =>
  prisma.$transaction(async (tx) => {
    const grant = await tx.planGrant.findUnique({ where: { id: grantId }, select: { startsAt: true, endsAt: true } });
    if (!grant || grant.endsAt <= now) return null;
    // endsAt never before startsAt: a future grant ends at its start, i.e. never runs
    const endsAt = grant.startsAt > now ? grant.startsAt : now;
    return tx.planGrant.update({ where: { id: grantId }, data: { endsAt }, select: GRANT_SELECT });
  });

// Webhook events

/** Record a Stripe event id before handling it. -> false when it was already recorded (a retry). */
export const recordStripeEvent = async ({ id, type }) => {
  try {
    await prisma.stripeEvent.create({ data: { id, type } });
    return true;
  } catch (err) {
    if (err?.code === 'P2002') return false;
    throw err;
  }
};

/** Forget an event whose handling failed, so Stripe's retry runs it again. */
export const forgetStripeEvent = (id) => prisma.stripeEvent.deleteMany({ where: { id } });

/** Retention, for the daily cron: events handled over `olderThanDays` ago. -> `{ count }` */
export const deleteOldStripeEvents = ({ olderThanDays = 90 } = {}) => {
  if (!Number.isFinite(olderThanDays) || olderThanDays < 1) {
    throw new RangeError(`deleteOldStripeEvents: olderThanDays must be 1 or more, got ${olderThanDays}`);
  }
  return prisma.stripeEvent.deleteMany({ where: { processedAt: { lt: new Date(Date.now() - olderThanDays * DAY_MS) } } });
};
