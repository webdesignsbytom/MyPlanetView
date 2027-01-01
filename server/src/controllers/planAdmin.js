// Admin (ADMIN or DEVELOPER): complimentary memberships, and moving a map to another
// account when its owner can't (docs/API.md, "Plans and billing" and "Transferring a map").
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createBillingEvent, createMapEvent } from '../event/travelUtils.js';
import { sanitizeEmail, sanitizeText } from '../utils/sanitize.js';
import { isEmail, isUuid } from '../utils/travelValidation.js';
import { GRANT_MONTHS, MAX_EXTRA_MAPS, PAID_PLAN_IDS } from '../utils/constants/plans.js';
import { FOR_LIFE_ENDS_AT } from '../utils/promoCodes.js';
import { addMonths, effectivePlan, grantIsActive } from '../utils/plans.js';
import { createGrantInDB, endGrantInDB, findGrant, findGrantsForUser, findSubscription } from '../domain/billing.js';
import { findUserById, findUserForTransfer } from '../domain/users.js';
import { findMapAccess } from '../domain/maps.js';
import { ensureDefaultMap, transferMap } from '../services/travel/maps.js';
import { badRequest, conflict, forbidden, handler, notFound } from './helpers/travel.js';
import { staffAccountKey } from '../utils/userPermissions.js';
import { runAfterResponse } from '../utils/background.js';
import { syncExtraMapsPrice } from '../services/billing/extraMapsPrice.js';

const REASON_MAX = 200;

// The admin rules for accounts (checkAdminAction) hold for memberships too: only a developer
// gives or ends one on a staff account, a developer's (25 Dec 2026, the user's wish: admins they
// hire can't touch the owner's account) or an admin's (31 Dec 2026: admins manage members only).
// The message when the caller may not, else null.
const staffRefusal = (target, req) => {
  const key = staffAccountKey({ actor: req.user, target });
  return key ? EVENT_MESSAGES[key] : null;
};

const grantView = (grant, now = new Date()) => ({
  id: grant.id,
  plan: grant.plan,
  startsAt: grant.startsAt,
  endsAt: grant.endsAt,
  extraMaps: grant.extraMaps ?? 0,
  reason: grant.reason,
  grantedById: grant.grantedById,
  createdAt: grant.createdAt,
  active: grantIsActive(grant, now),
});

// A user's grants, newest first, and the plan they have now
export const listGrantsHandler = handler(DOMAINS.billing, 'List plan grants', async (req, res) => {
  const target = await findUserById(req.params.userId);
  if (!target) return notFound(req, res, DOMAINS.billing, EVENT_MESSAGES.userNotFound);
  const now = new Date();
  const [grants, subscription] = await Promise.all([findGrantsForUser(target.id), findSubscription(target.id)]);
  const { plan, source } = effectivePlan({ subscription, grants, now });
  return sendDataResponse(res, 200, { grants: grants.map((g) => grantView(g, now)), plan, source });
});

const isMonths = (value) => Number.isInteger(value) && value >= GRANT_MONTHS.min && value <= GRANT_MONTHS.max;
const isExtraMaps = (value) => Number.isInteger(value) && value >= 0 && value <= MAX_EXTRA_MAPS;

/**
 * `{ plan: 'REGULAR' | 'PREMIUM', months: 1–36 | forLife: true, extraMaps = 0, reason? }`: from
 * now, for whole months or for life (ending FOR_LIFE_ENDS_AT), with `extraMaps` more maps on
 * the plan while it runs (3 Dec 2026, the user's wish: Business for life on one map for some,
 * First Class on all three for others; utils/mapSlots.js)
 */
export const createGrantHandler = handler(DOMAINS.billing, 'Create plan grant', async (req, res) => {
  const target = await findUserById(req.params.userId);
  if (!target) return notFound(req, res, DOMAINS.billing, EVENT_MESSAGES.userNotFound);
  if (target.id === req.user.id) return forbidden(req, res, DOMAINS.billing, EVENT_MESSAGES.cannotGrantSelf);
  const refusal = staffRefusal(target, req);
  if (refusal) return forbidden(req, res, DOMAINS.billing, refusal);

  const { plan, months, forLife = false, extraMaps = 0, reason } = req.body || {};
  const length = forLife === true ? months === undefined || months === null : forLife === false && isMonths(months);
  if (!PAID_PLAN_IDS.includes(plan) || !length || !isExtraMaps(extraMaps)) {
    return badRequest(req, res, DOMAINS.billing, EVENT_MESSAGES.invalidGrant);
  }
  const now = new Date();
  const grant = await createGrantInDB({
    userId: target.id,
    plan,
    startsAt: now,
    endsAt: forLife ? FOR_LIFE_ENDS_AT : addMonths(now, months),
    extraMaps,
    reason: sanitizeText(reason, { maxLength: REASON_MAX }),
    grantedById: req.user.id,
  });
  // The reason is free text: it stays out of the event
  const detail = `plan=${plan} ${forLife ? 'forLife' : `months=${months}`} extraMaps=${extraMaps}`;
  logEvent(createBillingEvent({ user: req.user, action: 'Grant Create Success', id: grant.id, targetId: target.id, detail, statusCode: 201 }));
  // Extra maps they pay for move to the new plan's price (docs/API.md "Extra maps")
  runAfterResponse(syncExtraMapsPrice(target.id));
  return sendDataResponse(res, 201, { grant: grantView(grant, now) });
});

// End a grant now (the account drops to its other plan, or Economy; nothing is deleted)
export const endGrantHandler = handler(DOMAINS.billing, 'End plan grant', async (req, res) => {
  const grant = isUuid(req.params.grantId) ? await findGrant(req.params.grantId) : null;
  if (!grant) return notFound(req, res, DOMAINS.billing, EVENT_MESSAGES.grantNotFound);
  const refusal = staffRefusal(await findUserById(grant.userId), req);
  if (refusal) return forbidden(req, res, DOMAINS.billing, refusal);
  const ended = await endGrantInDB(grant.id);
  if (!ended) return conflict(req, res, DOMAINS.billing, EVENT_MESSAGES.grantAlreadyEnded);
  logEvent(createBillingEvent({ user: req.user, action: 'Grant End Success', id: grant.id, targetId: grant.userId }));
  runAfterResponse(syncExtraMapsPrice(grant.userId));
  return sendDataResponse(res, 200, { grant: grantView(ended) });
});

/**
 * `{ mapId, toEmail, keepOldOwnerAsEditor = false }`: an admin moves a map when its
 * owner can't (a death, a lost address), after checking off the site. The new owner
 * needs an active account (not necessarily on the map yet). Same effects as the
 * owner's transfer, grace included.
 */
export const adminTransferMapHandler = handler(DOMAINS.maps, 'Admin transfer map', async (req, res) => {
  const body = req.body || {};
  const keepOldOwnerAsEditor = body.keepOldOwnerAsEditor ?? false;
  if (typeof keepOldOwnerAsEditor !== 'boolean') return badRequest(req, res, DOMAINS.maps, EVENT_MESSAGES.malformedData);
  const map = isUuid(body.mapId) ? await findMapAccess(body.mapId, null) : null;
  if (!map) return notFound(req, res, DOMAINS.maps, EVENT_MESSAGES.mapNotFound);
  const email = sanitizeEmail(body.toEmail);
  if (!isEmail(email)) return badRequest(req, res, DOMAINS.maps, EVENT_MESSAGES.invalidEmail);

  const target = await findUserForTransfer({ email });
  if (!target || target.isActive === false) return badRequest(req, res, DOMAINS.maps, EVENT_MESSAGES.transferTargetNoAccount);
  if (target.id === map.ownerId) return badRequest(req, res, DOMAINS.maps, EVENT_MESSAGES.transferToSelf);
  // The admin rules for accounts (checkAdminAction) hold here too: never to the admin's own
  // account, a staff member's map (a developer's or another admin's) only by a developer, and
  // the new owner verified, as the owner's own transfer needs (19 Nov 2026, the audit; staff
  // since 31 Dec 2026)
  if (target.id === req.user.id) return forbidden(req, res, DOMAINS.maps, EVENT_MESSAGES.cannotTransferToSelfAdmin);
  const owner = await findUserById(map.ownerId);
  const refusal = owner?.id === req.user.id ? null : staffRefusal(owner, req);
  if (refusal) return forbidden(req, res, DOMAINS.maps, refusal);
  if (target.emailVerified !== true) return badRequest(req, res, DOMAINS.maps, EVENT_MESSAGES.transferTargetNotReady);

  const result = await transferMap({ mapId: map.id, toUserId: target.id, keepOldOwnerAsEditor });
  if (!result) return notFound(req, res, DOMAINS.maps, EVENT_MESSAGES.mapNotFound);
  if (result.wasDefault) {
    const oldOwner = await findUserById(result.fromUserId);
    if (oldOwner) await ensureDefaultMap(oldOwner);
  }
  logEvent(createMapEvent({
    user: req.user,
    action: 'Admin Transfer Success',
    id: map.id,
    targetId: target.id,
    detail: `from=${result.fromUserId} keepOldOwnerAsEditor=${keepOldOwnerAsEditor} grace=${Boolean(result.graceUntil)}`,
  }));
  return sendDataResponse(res, 200, {
    map: { id: map.id, name: map.name, ownerId: target.id, previousOwnerId: result.fromUserId, graceUntil: result.graceUntil },
  });
});
