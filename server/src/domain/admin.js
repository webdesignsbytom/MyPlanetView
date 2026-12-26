// The admin pages' own reads (the audit, 26 Nov 2026): the overview's counts, each daily job's
// last run, who gets told when one fails, and gifts and referral rewards for support. Thin
// queries; the shaping is utils/adminViews.js. Counts are plain COUNTs and sums over whole
// tables: fine for a page an admin opens now and then.
import { prisma } from '../prisma.js';
import { COUNTING_SUBSCRIPTION_STATUSES, PAID_PLAN_IDS } from '../utils/constants/plans.js';
import { ROLES } from '../utils/constants/userConstants.js';
import { FOR_LIFE_ENDS_AT } from '../utils/promoCodes.js';
import { DOMAINS } from '../utils/responses/responses.js';
import { CRON_JOB_IDS, cronAction } from '../utils/cronRuns.js';
import { LIVE_MAP } from './maps.js';
import { findPaidSubscriptionRuns } from './subscriptionRuns.js';
import { recentTrialsSince } from '../utils/priceNumbers.js';
import { DAY_MS } from '../utils/time.js';

const since = (now, days) => ({ gte: new Date(now.getTime() - days * DAY_MS) });

/**
 * The price numbers (docs/history/HISTORY.md job 21; utils/priceNumbers.js priceNumbersView): the paid
 * plans' subscriptions by plan, interval, status and cancel flag; the trials by plan and outcome,
 * all time and those started in the last 30 days; and every subscription that ever paid.
 */
export async function findPriceNumbers(now = new Date()) {
  const countAll = { _count: { _all: true } };
  const [subscriptions, allTime, recent, runs] = await Promise.all([
    prisma.subscription.groupBy({
      by: ['plan', 'interval', 'status', 'cancelAtPeriodEnd'],
      where: { plan: { in: [...PAID_PLAN_IDS] }, status: { in: ['active', 'past_due', 'trialing'] } },
      ...countAll,
    }),
    prisma.planTrial.groupBy({ by: ['plan', 'outcome'], ...countAll }),
    prisma.planTrial.groupBy({ by: ['plan', 'outcome'], where: { startedAt: { gte: recentTrialsSince(now) } }, ...countAll }),
    findPaidSubscriptionRuns([...PAID_PLAN_IDS]),
  ]);
  return { subscriptions, trials: { allTime, recent }, runs };
}

/**
 * Where sign-ups come from (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3): every
 * account by its source and whether it was made in the last 30 days, with how far each got:
 * verified; a country marked on a map it owns (not a traveller's birthplace, which setting the
 * map up marks); a photo uploaded; something shared (a map's or trip's link turned on, someone
 * added to a map, or an invite sent); a free trial; paying (a subscription active or past due).
 * One query over every account: from the database, so every account counts, cookies or not.
 * -> rows for utils/signupSources.js signupSourcesView.
 */
export function findSignupFunnel(now = new Date()) {
  const recentFrom = new Date(now.getTime() - 30 * DAY_MS);
  return prisma.$queryRaw`
    SELECT
      COALESCE(p."signupSource", '') AS "source",
      u."createdAt" >= ${recentFrom} AS "recent",
      count(*)::int AS "signedUp",
      count(*) FILTER (WHERE u."emailVerified")::int AS "verified",
      count(*) FILTER (WHERE EXISTS (
        SELECT 1 FROM "country_visit" v JOIN "travel_map" m ON m."id" = v."mapId"
        WHERE m."ownerId" = u."id" AND v."status" IN ('VISITED', 'LIVED')
          AND NOT EXISTS (SELECT 1 FROM "traveller" t WHERE t."mapId" = m."id" AND t."birthCountryCode" = v."countryCode")
      ))::int AS "markedCountry",
      count(*) FILTER (WHERE EXISTS (SELECT 1 FROM "photo" ph WHERE ph."uploaderId" = u."id"))::int AS "addedPhoto",
      count(*) FILTER (WHERE
        EXISTS (SELECT 1 FROM "travel_map" m WHERE m."ownerId" = u."id" AND (
          m."linkAccess" = 'ANYONE_WITH_LINK'
          OR EXISTS (SELECT 1 FROM "map_member" mm WHERE mm."mapId" = m."id")
          OR EXISTS (SELECT 1 FROM "trip" tr WHERE tr."mapId" = m."id" AND tr."linkAccess" = 'ANYONE_WITH_LINK')
        ))
        OR EXISTS (SELECT 1 FROM "share_invite" si WHERE si."invitedById" = u."id")
      )::int AS "shared",
      count(*) FILTER (WHERE EXISTS (SELECT 1 FROM "plan_trial" pt WHERE pt."userId" = u."id"))::int AS "trial",
      count(*) FILTER (WHERE EXISTS (
        SELECT 1 FROM "subscription" s WHERE s."userId" = u."id" AND s."status" IN ('active', 'past_due')
      ))::int AS "paying"
    FROM "user" u
    LEFT JOIN "profile" p ON p."userId" = u."id"
    GROUP BY 1, 2`;
}

/** The overview's raw counts at `now` (utils/adminViews.js overviewView shapes them). */
export async function findOverviewCounts(now = new Date()) {
  const [
    accounts,
    verified,
    deactivated,
    newDay,
    newWeek,
    newMonth,
    maps,
    trips,
    photoKinds,
    mediaBytes,
    videoBytes,
    subscriptions,
    grants,
    grantsForLife,
    giftsPaid,
    giftsRedeemed,
    giftsRefunded,
    referralKinds,
    feedbackNew,
  ] = await Promise.all([
    prisma.user.count(),
    prisma.user.count({ where: { emailVerified: true } }),
    prisma.user.count({ where: { isActive: false } }),
    prisma.user.count({ where: { createdAt: since(now, 1) } }),
    prisma.user.count({ where: { createdAt: since(now, 7) } }),
    prisma.user.count({ where: { createdAt: since(now, 30) } }),
    prisma.travelMap.count({ where: LIVE_MAP }),
    prisma.trip.count(),
    prisma.photo.groupBy({ by: ['kind'], _count: { _all: true } }),
    prisma.mediaItem.aggregate({ _sum: { bytes: true } }),
    prisma.photo.aggregate({ _sum: { videoBytes: true } }),
    prisma.subscription.groupBy({ by: ['plan', 'status'], where: { status: { in: [...COUNTING_SUBSCRIPTION_STATUSES] } }, _count: { _all: true } }),
    prisma.planGrant.groupBy({ by: ['plan'], where: { startsAt: { lte: now }, endsAt: { gt: now } }, _count: { _all: true } }),
    prisma.planGrant.count({ where: { startsAt: { lte: now }, endsAt: { gte: FOR_LIFE_ENDS_AT } } }),
    prisma.giftCode.count({ where: { paidAt: { not: null } } }),
    prisma.giftCode.count({ where: { redeemedAt: { not: null } } }),
    prisma.giftCode.count({ where: { refundedAt: { not: null } } }),
    prisma.referralReward.groupBy({ by: ['kind'], _count: { _all: true } }),
    prisma.feedbackReport.count({ where: { status: 'NEW' } }),
  ]);
  return {
    accounts,
    verified,
    deactivated,
    newDay,
    newWeek,
    newMonth,
    maps,
    trips,
    photoKinds,
    storageBytes: (mediaBytes._sum.bytes ?? 0) + (videoBytes._sum.videoBytes ?? 0),
    subscriptions,
    grants,
    grantsForLife,
    giftsPaid,
    giftsRedeemed,
    giftsRefunded,
    referralKinds,
    feedbackNew,
  };
}

/** Each daily job's newest run in the audit log (none for a job that never ran). */
export const findLastCronRuns = () =>
  Promise.all(
    CRON_JOB_IDS.map((job) =>
      prisma.appEvent.findFirst({
        where: { domain: DOMAINS.cron, action: cronAction(job) },
        orderBy: { createdAt: 'desc' },
        select: { action: true, level: true, createdAt: true, metadata: true },
      }),
    ),
  ).then((runs) => runs.filter(Boolean));

/** Who is told when a daily job fails: the site's active, verified admins and developers (10 at most). */
export const findAlertRecipients = () =>
  prisma.user
    .findMany({
      where: { role: { in: [ROLES.ADMIN, ROLES.DEVELOPER] }, isActive: true, emailVerified: true },
      select: { email: true },
      orderBy: { createdAt: 'asc' },
      take: 10,
    })
    .then((users) => users.map((user) => user.email));

const PERSON = { select: { id: true, name: true, email: true } };
const GIFT_SELECT = {
  id: true,
  code: true,
  plan: true,
  months: true,
  amountPence: true,
  currency: true,
  toName: true,
  paidAt: true,
  refundedAt: true,
  redeemedAt: true,
  createdAt: true,
  buyer: PERSON,
  redeemedBy: PERSON,
  grant: { select: { startsAt: true, endsAt: true } },
};

/** Gifts for the admin: the one with this code (normalised), else the newest `take` bought. */
export const findGiftsForAdmin = ({ code = null, take = 30 } = {}) =>
  code
    ? prisma.giftCode.findMany({ where: { code }, select: GIFT_SELECT })
    : prisma.giftCode.findMany({ where: { paidAt: { not: null } }, orderBy: { paidAt: 'desc' }, take, select: GIFT_SELECT });

/** The newest `take` referral rewards, with who earned each and for which friend. */
export const findReferralRewardsForAdmin = ({ take = 50 } = {}) =>
  prisma.referralReward.findMany({
    orderBy: { createdAt: 'desc' },
    take,
    select: {
      id: true,
      kind: true,
      amountPence: true,
      currency: true,
      appliedAt: true,
      createdAt: true,
      referrer: PERSON,
      friend: { select: { id: true, name: true } },
      planGrant: { select: { plan: true, startsAt: true, endsAt: true } },
    },
  });

/** Whether a yearly reminder (utils/reminders.js) has been emailed for `year` (its entry's metadata). */
export const findReminderSentFor = (action, year) =>
  prisma.appEvent
    .findFirst({ where: { domain: DOMAINS.cron, action, metadata: { path: ['year'], equals: year } }, select: { id: true } })
    .then(Boolean);
