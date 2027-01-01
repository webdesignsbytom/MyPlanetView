import { deleteUnpaidGiftsInDB } from '../domain/gifts.js';
import { deleteOldShopDraftsInDB, forgetFinishedShopOrdersInDB } from '../domain/shop.js';
import { resendPaidShopOrders } from '../services/shop/orders.js';
import { SHOP_CLAIMS_DAYS, SHOP_DRAFT_DAYS } from '../utils/shop.js';
import { GIFT_UNPAID_DAYS } from '../utils/gifts.js';
import { LATE_PAYMENT_DAYS } from '../utils/checkoutPayments.js';
import crypto from 'node:crypto';
import { deleteOrphanStreamVideos } from '../services/stream/videos.js';
import { continueApprovedCopies } from '../services/travel/travelCopies.js';
import { purgeExpiredMapBin } from '../services/travel/mapBin.js';
import { refreshChallenges } from '../services/travel/challenges.js';
import { giveDueReferralRewards } from '../services/billing/referrals.js';
import { syncRecentPlanChanges } from '../services/billing/extraMapsPrice.js';
import { deleteLapsedDeactivatedAccounts } from '../services/system/deactivatedAccounts.js';
import { settleDeactivatedRenewals } from '../services/billing/deactivationRenewal.js';
import {
  mintUploadUrl,
  signDownloadUrl,
  hardDeleteObject,
  confirmUpload,
  deleteOrphanUploads,
} from '../services/s3/mediaService.js';
import { deleteExpiredAuthRateLimits, deleteExpiredRateLimits } from '../middleware/dbRateLimit.js';
import { deleteOldEvents } from '../domain/events.js';
import { deleteOldInvites } from '../domain/sharing.js';
import { deleteOldTripOffers } from '../domain/tripOffers.js';
import { deleteExpiredSessions, deleteExpiredVerifications } from '../domain/users.js';
import { deleteOldStripeEvents } from '../domain/billing.js';
import { deleteUnnamedGuessPlays } from '../domain/guessGames.js';
import { UNNAMED_PLAY_DAYS } from '../utils/guessGames.js';
import { deleteLapsedFoundingHoldsInDB } from '../domain/foundingPlaces.js';
import { DATABASE_UNREACHABLE, cleanupProblems } from '../utils/cronRuns.js';
import { recordCronRun } from '../services/system/cronRuns.js';
import { waitForDatabase } from '../services/system/databaseReady.js';
import { sendDueReminders } from '../services/system/reminders.js';
import { sanitizeText } from '../utils/sanitize.js';
import { logEvent } from '../utils/events/logEvent.js';
import { ServerErrorEvent, createGenericErrorEvent } from '../event/errorUtils.js';
import { DOMAINS, RESPONSE_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { DAY_MS } from '../utils/time.js';

// A 4xx from the media service is meant for the client (fixed messages, no internals).
// Anything else is logged, and the client only gets the generic 500 message.
// The site's usual replies, { status, data } or { status, message } (audit 2, 22 Dec 2026, A2;
// these routes used to answer { error, message } and the bare result)
const sendFailure = (req, res, err, what) => {
  const status = Number(err?.status);
  if (Number.isInteger(status) && status >= 400 && status < 500) {
    return sendMessageResponse(res, status, err.message);
  }
  console.error(`[media] ${what} failed:`, err);
  logEvent(createGenericErrorEvent(
    new ServerErrorEvent(req.user, DOMAINS.system, `[media] ${what} failed: ${String(err?.message || err)}`)
  ));
  return sendMessageResponse(res, 500, RESPONSE_MESSAGES.ServerErrorEvent);
};

const matchesSecret = (header, secret) => {
  const expected = Buffer.from(`Bearer ${secret}`);
  const given = Buffer.from(String(header || ''));
  return given.length === expected.length && crypto.timingSafeEqual(given, expected);
};

// Vercel stops the function after 60 s (vercel.json, maxDuration). The orphan clean-up
// starts no new batch after this long from the start of the request, which leaves
// time for the batch in hand and the reply. What's left waits for the next day.
export const CRON_BUDGET_MS = 40_000;

// One purge; a failure is logged and counts as null, and never stops the others
const purge = (name, run) =>
  Promise.resolve()
    .then(run)
    .then((result) => result?.count ?? 0)
    .catch((err) => {
      console.error(`[cron] ${name} purge failed:`, err);
      return null;
    });

// Vercel cron, daily (needs CRON_SECRET): retention purges, then unused uploads
export const cleanupOrphanUploadsHandler = async (req, res) => {
  const startedAt = Date.now();
  const secret = process.env.CRON_SECRET;
  if (!secret || !matchesSecret(req.headers.authorization, secret)) {
    return res.status(401).json({ status: 'fail', message: 'Unauthorized' });
  }

  // The database first, with a few tries (services/system/databaseReady.js; 31 Dec 2026, the
  // audit's LIVE-6). Still unreachable: nothing can run, so the run goes to Vercel's log and the
  // alert by email to the contact address (the admins' addresses are in the database)
  if (!(await waitForDatabase())) {
    await recordCronRun({ job: 'cleanup', startedAt, problems: [DATABASE_UNREACHABLE], databaseDown: true });
    return res.status(503).json({ status: 'error', message: 'Database unreachable.' });
  }

  // The cheap purges run first, together and each on its own, so a slow orphan
  // clean-up can't skip them: finished rate-limit windows (the site's own and, a day after
  // their last request, better-auth's sign-in counters), events older than 90 days (the
  // audit log keeps 90 days), expired sessions and verifications, invites accepted or
  // expired over 30 days ago, Stripe webhook event ids over 90 days old (Stripe
  // retries for 3 days at most), and Mux videos no row points at (an upload
  // never saved, a video deleted with its map or account; services/stream/videos.js). Also
  // approved travel copies nobody's browser finished (docs/API.md "Travel copies"), and gifts
  // whose Checkout was never finished (docs/API.md "Gifts"), and "Guess where I was" plays never
  // put on a leaderboard (docs/API.md "Guess where I was"), and founding members' places held by
  // a Checkout never finished or a trial that ended unpaid, a day after their hold ran out (they
  // stopped counting then; docs/API.md "Founding members' price"). The print shop's too
  // (docs/API.md "The print shop"): orders never paid, after two days; the address, gift note
  // and print file of orders finished 60 days ago; paid orders Printful doesn't have yet, sent again.
  // And maps deleted over 30 days ago, with their files (the bin: docs/API.md "Deleting a map"),
  // and every friends challenge's board worked out again, the finished ones settled (docs/history/HISTORY.md
  // job 23: ranks move even when nobody looks). And the invite months whose friend's first payment is
  // past its 14 days, unrefunded (docs/API.md "Give a month, get a month"). And the extra maps of anyone
  // whose free plan began or ended lately, at the price of the plan now in force (docs/API.md "Extra maps"). And
  // the accounts deactivated more than 30 days ago, deleted as "Delete my account" does, and the plans of
  // deactivated accounts set not to renew, or to renew again once back, where Stripe wasn't told at the
  // time (docs/API.md "Accounts", deactivated accounts)
  const [expiredRateLimits, expiredAuthRateLimits, oldEvents, expiredSessions, expiredVerifications, oldInvites, oldTripOffers, oldStripeEvents, orphanStreamVideos, travelCopiesFinished, unpaidGifts, unnamedGuessPlays, lapsedFoundingHolds, unpaidShopOrders, finishedShopOrders, shopOrdersResent, binnedMapsDeleted, challengesRefreshed, inviteMonthsGiven, extraMapsRepriced, deactivatedAccountsDeleted, deactivatedRenewalsSettled] =
    await Promise.all([
      purge('rate-limit', deleteExpiredRateLimits),
      purge('auth-rate-limit', () => deleteExpiredAuthRateLimits()),
      purge('event', () => deleteOldEvents()),
      purge('session', deleteExpiredSessions),
      purge('verification', deleteExpiredVerifications),
      purge('invite', () => deleteOldInvites()),
      purge('trip-offer', () => deleteOldTripOffers()),
      purge('stripe-event', () => deleteOldStripeEvents()),
      purge('stream-video', () => deleteOrphanStreamVideos({ budgetMs: 15000 })),
      purge('travel-copy', () => continueApprovedCopies({ budgetMs: 15000 })),
      // A gift whose late payment is on its way waits for it (docs/API.md "Late payments")
      purge('gift', () => deleteUnpaidGiftsInDB(new Date(Date.now() - GIFT_UNPAID_DAYS * DAY_MS), new Date(Date.now() - LATE_PAYMENT_DAYS * DAY_MS))),
      purge('guess-play', () => deleteUnnamedGuessPlays(new Date(Date.now() - UNNAMED_PLAY_DAYS * DAY_MS))),
      purge('founding-hold', () => deleteLapsedFoundingHoldsInDB(new Date(Date.now() - DAY_MS))),
      purge('shop-draft', () => deleteOldShopDraftsInDB({ olderThanDays: SHOP_DRAFT_DAYS })),
      purge('shop-finished', () => forgetFinishedShopOrdersInDB({ olderThanDays: SHOP_CLAIMS_DAYS })),
      purge('shop-resend', () => resendPaidShopOrders({ budgetMs: 15000 })),
      purge('map-bin', () => purgeExpiredMapBin({ budgetMs: 15000 })),
      purge('challenges', () => refreshChallenges({ budgetMs: 15000 })),
      purge('invite-month', () => giveDueReferralRewards({ budgetMs: 15000 })),
      purge('extra-maps-price', () => syncRecentPlanChanges({ budgetMs: 15000 })),
      purge('deactivated-account', () => deleteLapsedDeactivatedAccounts({ budgetMs: 15000 })),
      purge('deactivated-renewal', () => settleDeactivatedRenewals({ budgetMs: 10000 })),
    ]);
  const purged = {
    expiredRateLimits,
    expiredAuthRateLimits,
    oldEvents,
    expiredSessions,
    expiredVerifications,
    oldInvites,
    oldTripOffers,
    oldStripeEvents,
    orphanStreamVideos,
    travelCopiesFinished,
    unpaidGifts,
    unnamedGuessPlays,
    lapsedFoundingHolds,
    unpaidShopOrders,
    finishedShopOrders,
    shopOrdersResent,
    binnedMapsDeleted,
    challengesRefreshed,
    inviteMonthsGiven,
    extraMapsRepriced,
    deactivatedAccountsDeleted,
    deactivatedRenewalsSettled,
  };

  // Each run recorded, and a failure emails the admins (services/system/cronRuns.js; the audit,
  // 26 Nov 2026)
  let result = null;
  try {
    result = await deleteOrphanUploads({ deadline: startedAt + CRON_BUDGET_MS });
  } catch (err) {
    console.error('[media] orphan cleanup failed:', err);
  }
  // The yearly reminders to the admins (the magnetic poles: utils/reminders.js), once a year
  // each while due; never fails the run
  const remindersSent = await sendDueReminders();
  await recordCronRun({
    job: 'cleanup',
    startedAt,
    problems: cleanupProblems(purged, { uploadsFailed: !result }),
    summary: { ...purged, ...(result && typeof result === 'object' ? flatNumbers(result) : {}), remindersSent },
  });
  if (!result) return res.status(500).json({ status: 'error', message: 'Orphan cleanup failed.', data: { ...purged, remindersSent } });
  return res.json({ status: 'success', data: { ...result, ...purged, remindersSent } });
};

// A result's plain numbers and flags only (the run's summary)
const flatNumbers = (object) =>
  Object.fromEntries(Object.entries(object).filter(([, value]) => typeof value === 'number' || typeof value === 'boolean'));

// Body: { resource, contentType, bytes, filename?, cache? }. The URL is signed for that
// exact Content-Type and byte size (docs/API.md, "Generic uploads").
export const presignUploadHandler = async (req, res) => {
  try {
    const { resource, filename, contentType, bytes, cache } = req.body || {};

    if (typeof resource !== 'string' || typeof contentType !== 'string' || bytes === undefined) {
      return sendMessageResponse(res, 400, 'resource, contentType and bytes are required');
    }

    const userId = req?.user?.id || null;

    const out = await mintUploadUrl({
      resource,
      userId,
      filename: sanitizeText(filename, { maxLength: 200 }),
      contentType,
      bytes,
      cache,
    });

    return sendDataResponse(res, 200, {
      ...out,
      method: 'PUT',
      headers: { 'Content-Type': out.contentType },
    });
  } catch (e) {
    return sendFailure(req, res, e, 'presign');
  }
};

export const signViewHandler = async (req, res) => {
  try {
    const { key, ttl } = req.query || {};

    if (!key) return sendMessageResponse(res, 400, 'key required');

    const out = await signDownloadUrl({
      key: String(key),
      ttl: Number(ttl) || 300,
      user: req.user,
    });

    return sendDataResponse(res, 200, out);
  } catch (e) {
    return sendFailure(req, res, e, 'sign view');
  }
};

// HEADs the object: its real type and size must match the presign and the resource's
// rules, or the file is deleted and the answer is 400
export const confirmUploadHandler = async (req, res) => {
  try {
    const { key } = req.body || {};

    if (!key) return sendMessageResponse(res, 400, 'key required');

    const out = await confirmUpload({ key: String(key), user: req.user });

    return sendDataResponse(res, 200, out);
  } catch (e) {
    return sendFailure(req, res, e, 'confirm upload');
  }
};

export const deleteMediaHandler = async (req, res) => {
  try {
    const { key } = req.query || {};

    if (!key) return sendMessageResponse(res, 400, 'key required');

    // A file still in use stays (409): removing an avatar or a contact form has its own route
    await hardDeleteObject({ key: String(key), user: req.user, keepIfInUse: true });

    return res.sendStatus(204);
  } catch (e) {
    return sendFailure(req, res, e, 'delete');
  }
};
