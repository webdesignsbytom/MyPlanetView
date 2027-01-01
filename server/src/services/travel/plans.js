// The plan in force and the map slots, loaded for an account or for a map's owner.
// The rules are pure (utils/plans.js, utils/mapSlots.js); this reads their inputs.
import { findPlanInputsForMap, findPlanInputsForUser } from '../../domain/billing.js';
import { effectivePlan, extraMapsGiven, extraMapsPaid } from '../../utils/plans.js';
import { MAP_TIERS, mapSlots } from '../../utils/mapSlots.js';
import { TRANSFER_GRACE_DAYS, VIDEO_MAX_SECONDS, planOf } from '../../utils/constants/plans.js';
import { VIDEO_CONTENT_TYPES, VIDEO_MAX_BYTES } from '../../utils/constants/mediaConstants.js';
import { DAY_MS } from '../../utils/time.js';

/**
 * `{ plan, source, grant, subscription, grants, extraMapsPaid, extraMapsGiven, maps, slots }`
 * from the inputs domain/billing.js reads (`grants`: the memberships in force). Extra maps paid
 * for (the subscription's) and given free (the memberships') each put one more map on the plan.
 */
export function planStateFrom({ subscription, grants, maps }, now = new Date()) {
  const paid = extraMapsPaid(subscription);
  const given = extraMapsGiven(grants, now);
  return {
    ...effectivePlan({ subscription, grants, now }),
    subscription,
    grants,
    extraMapsPaid: paid,
    extraMapsGiven: given,
    maps,
    slots: mapSlots({ maps, extraMapsPaid: paid, extraMapsGiven: given, now }),
  };
}

/** An account's plan and map slots. */
export const loadUserPlan = async (userId, now = new Date()) => planStateFrom(await findPlanInputsForUser(userId, now), now);

/**
 * A map's plan: its owner's when the map is on it (the main map, a grace period, a paid extra
 * map), else Economy's (one of the free maps, or a locked one; 19 Nov 2026, utils/mapSlots.js),
 * and whether the map is locked (no new photos). `plan` is the map's, `accountPlan` the
 * owner's, `tier` PLAN, ECONOMY or LOCKED.
 * -> `{ ...planStateFrom, plan, accountPlan, tier, ownerId, locked, graceUntil, upgradedAt }`, or null when there's no such map
 */
export async function loadMapPlan(mapId, now = new Date()) {
  const inputs = await findPlanInputsForMap(mapId, now);
  if (!inputs) return null;
  const state = planStateFrom(inputs, now);
  const tier = state.slots.tiers[mapId] ?? MAP_TIERS.LOCKED;
  const map = inputs.maps.find((m) => m.id === mapId);
  return {
    ...state,
    plan: tier === MAP_TIERS.PLAN ? state.plan : 'FREE',
    accountPlan: state.plan,
    tier,
    ownerId: inputs.ownerId,
    locked: tier === MAP_TIERS.LOCKED,
    // Only while the grace is what keeps it on the plan (utils/mapSlots.js graceIds): never the
    // main map, one with room for it anyway, or one whose slot freed up (2 Jan 2027, the browser
    // test run's findings 41 and 42: those were told they'd need paying for)
    graceUntil: state.slots.graceIds.includes(mapId) ? map.graceUntil : null,
    upgradedAt: map?.upgradedAt ?? null,
  };
}

/**
 * What an uploader needs to know before adding photos to a map (or a trip on it): the
 * owner's plan's `keepsOriginals` and `photosPerCountry`, and whether the map is locked.
 * The same shape on GET /maps/:mapId and GET /trips/:tripId. -> null when there's no such map
 */
export const uploadRulesFrom = (mapPlan) =>
  mapPlan && {
    keepsOriginals: planOf(mapPlan.plan).limits.keepsOriginals,
    photosPerCountry: planOf(mapPlan.plan).limits.photosPerCountry,
    // Videos (First Class): how many per country, how long and how big (docs/API.md "Videos")
    videos: planOf(mapPlan.plan).limits.videos
      ? {
          perCountry: planOf(mapPlan.plan).limits.videosPerCountry,
          maxSeconds: VIDEO_MAX_SECONDS,
          maxBytes: VIDEO_MAX_BYTES,
          contentTypes: VIDEO_CONTENT_TYPES,
        }
      : null,
    locked: mapPlan.locked,
    // Which plan they come from, and whether the map is on its owner's (PLAN) or one of the
    // free maps on Economy (ECONOMY): the upgrade dialog says what would lift a limit (7 Dec 2026)
    plan: mapPlan.plan,
    tier: mapPlan.tier,
  };

export const loadUploadRules = async (mapId, now = new Date()) => uploadRulesFrom(await loadMapPlan(mapId, now));

/**
 * A map moving to a new owner, `inputs` their plan inputs (findPlanInputsForUser, read in the
 * transfer's transaction) and `earlier` the map's grace date from an earlier transfer.
 * Once per map (17 Nov 2026, the audit; across any chain of hand-overs and making it the main map
 * since 2 Jan 2027): a map's grace date is its record and is never wiped, so it gets
 * TRANSFER_GRACE_DAYS of grace only the first time it reaches an owner with no free map slot.
 * When they have room it needs none, and none is started; a date it had stays on it (passing it
 * through an owner with room would otherwise give it 60 fresh days the next time).
 * -> `{ graceUntil, shownUntil }`: the date to keep on the map, and the one to tell the people
 * handing it over (the admin's card, the log): only while the new owner needs it (2 Jan 2027, the
 * browser test run's finding 41: a map handed back to an owner with room was said to need paying for)
 */
export function graceForNewOwner({ mapId, earlier = null, inputs, now = new Date() }) {
  const others = inputs.maps.filter((m) => m.id !== mapId);
  const { slots } = planStateFrom({ ...inputs, maps: others }, now);
  if (slots.canCreate) return { graceUntil: earlier, shownUntil: null };
  const graceUntil = earlier ?? new Date(now.getTime() + TRANSFER_GRACE_DAYS * DAY_MS);
  return { graceUntil, shownUntil: graceUntil.getTime() > now.getTime() ? graceUntil : null };
}
