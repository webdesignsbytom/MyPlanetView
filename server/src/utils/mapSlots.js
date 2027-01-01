// Which of an owner's maps run on their plan, which on Economy, and which are locked
// (docs/API.md, "Map limits"). Pure, like access.js.
//
// Every account owns FREE_MAPS maps without paying (19 Nov 2026, the user's wish; it was 1),
// all on its plan (INCLUDED_MAPS; 25 Dec 2026, the user's wish: it was the main map only, and
// FREE_ECONOMY_MAPS more on Economy's limits, now 0, so the ECONOMY tier never comes up).
// Each extra map paid for, or given free with a complimentary membership (3 Dec 2026), is one
// more map on the plan. An owner's maps are:
// - on the plan (`PLAN`): the default map, always; any in a transfer's grace period
//   (`graceUntil` after now), whatever the slots; then the first `extraMapsPaid` +
//   `extraMapsGiven` others. The
//   maps the owner chose to upgrade (`upgradedAt`, POST /maps/:mapId/upgrade) come first, in
//   the order they were chosen; then the rest oldest first (`createdAt`), maps that came by
//   transfer (`graceUntil` set, now past) after the owner's own;
// - on Economy (`ECONOMY`): the next FREE_ECONOMY_MAPS, in the same order;
// - locked (`LOCKED`): any more (after a payment stops, or a map handed over to someone who
//   already has their maps): viewable, shareable and editable, but no new photos. Nothing is
//   ever deleted for lack of payment.
import { FREE_ECONOMY_MAPS, INCLUDED_MAPS } from './constants/plans.js';

const time = (value) => (value instanceof Date ? value.getTime() : new Date(value).getTime());

export const inGrace = (map, now = new Date()) => Boolean(map?.graceUntil) && time(map.graceUntil) > time(now);

export const MAP_TIERS = Object.freeze({ PLAN: 'PLAN', ECONOMY: 'ECONOMY', LOCKED: 'LOCKED' });

// Chosen upgrades first (oldest choice first), then own maps before transferred ones, oldest first
const byQueue = (a, b) =>
  Number(!a.upgradedAt) - Number(!b.upgradedAt) ||
  (a.upgradedAt && b.upgradedAt ? time(a.upgradedAt) - time(b.upgradedAt) : 0) ||
  Number(Boolean(a.graceUntil)) - Number(Boolean(b.graceUntil)) ||
  time(a.createdAt) - time(b.createdAt) ||
  String(a.id).localeCompare(String(b.id));

/**
 * `maps`: the owner's maps, `[{ id, isDefault, createdAt, graceUntil, upgradedAt? }]`;
 * `extraMapsPaid` the subscription's, `extraMapsGiven` the memberships' (utils/plans.js).
 * -> `{ planIds, economyIds, lockedIds, activeIds, tiers, slots, used, canCreate }`:
 * `tiers` maps each id to PLAN, ECONOMY or LOCKED; `activeIds` are the ones not locked;
 * `slots` is INCLUDED_MAPS plus every extra map (the maps on the plan); `used` counts the
 * maps on the plan (grace ones too); a new map fits (`canCreate`) while fewer than
 * `slots + FREE_ECONOMY_MAPS` maps are active. `graceIds` are the maps their grace period keeps
 * on the plan (graceIdsFrom): the only ones whose grace date is shown.
 */
const wholeCount = (value) => Math.max(0, Math.floor(Number(value) || 0));

/**
 * Which maps in a transfer's grace would be locked once every grace period is over: the ones to
 * tell they'll need paying for (docs/API.md "Map limits"). A map's grace date is its record and
 * stays on it (once per map, whoever holds it), so a map can be in grace with room for it anyway:
 * the main map, one handed back to an owner with a free slot, or one whose slot freed up later.
 * Those are on the plan, and saying they'll need paying for was wrong (2 Jan 2027, the browser
 * test run's findings 41 and 42). Worked out as things will stand when the last grace ends.
 */
function graceIdsFrom({ maps, extraMapsPaid, extraMapsGiven, now }) {
  const graced = maps.filter((m) => !m.isDefault && inGrace(m, now));
  if (!graced.length) return [];
  const lastEnd = new Date(Math.max(...graced.map((m) => time(m.graceUntil))));
  const after = mapSlots({ maps, extraMapsPaid, extraMapsGiven, now: lastEnd });
  return graced.filter((m) => after.tiers[m.id] === MAP_TIERS.LOCKED).map((m) => m.id);
}

export function mapSlots({ maps = [], extraMapsPaid = 0, extraMapsGiven = 0, now = new Date() } = {}) {
  const extra = wholeCount(extraMapsPaid) + wholeCount(extraMapsGiven);
  const onPlan = new Set();
  for (const map of maps) if (map.isDefault || inGrace(map, now)) onPlan.add(map.id);

  // With no default map (briefly, after handing it over) the included slot goes to the
  // first map in the queue, as an extra map would
  const includedLeft = Math.max(0, INCLUDED_MAPS - maps.filter((m) => m.isDefault).length);
  const queue = maps.filter((m) => !onPlan.has(m.id)).sort(byQueue);
  const planned = queue.slice(0, includedLeft + extra);
  for (const map of planned) onPlan.add(map.id);
  const rest = queue.slice(planned.length).sort((a, b) => byQueue({ ...a, upgradedAt: null }, { ...b, upgradedAt: null }));
  const onEconomy = new Set(rest.slice(0, FREE_ECONOMY_MAPS).map((m) => m.id));

  const tierOf = (id) => (onPlan.has(id) ? MAP_TIERS.PLAN : onEconomy.has(id) ? MAP_TIERS.ECONOMY : MAP_TIERS.LOCKED);
  const slots = INCLUDED_MAPS + extra;
  return {
    planIds: maps.filter((m) => onPlan.has(m.id)).map((m) => m.id),
    economyIds: maps.filter((m) => onEconomy.has(m.id)).map((m) => m.id),
    lockedIds: maps.filter((m) => tierOf(m.id) === MAP_TIERS.LOCKED).map((m) => m.id),
    activeIds: maps.filter((m) => tierOf(m.id) !== MAP_TIERS.LOCKED).map((m) => m.id),
    tiers: Object.fromEntries(maps.map((m) => [m.id, tierOf(m.id)])),
    slots,
    freeEconomyMaps: FREE_ECONOMY_MAPS,
    used: onPlan.size,
    canCreate: onPlan.size + onEconomy.size < slots + FREE_ECONOMY_MAPS,
    graceIds: graceIdsFrom({ maps, extraMapsPaid, extraMapsGiven, now }),
  };
}

/** Is this map locked among its owner's maps? */
export const isMapLocked = (mapId, slots) => slots.lockedIds.includes(mapId);

/**
 * Which of an owner's maps becomes their main map when the main one has gone to someone else
 * and they still own others (2 Jan 2027, the browser test run's finding 41: a blank "My map" was
 * made instead, which took one of the 3 free slots, so the map handed back later was a 4th map
 * with a grace period). It's the first map in the plan's queue (byQueue): one the owner chose to
 * keep on their plan, else their own maps oldest first, then maps that came by transfer. That's
 * the map the plan gives its first slot to anyway, so the same maps stay on the plan. A map still
 * in a transfer's grace comes last: it's on the plan already, and as the main map it would take
 * a slot from another. `maps`: the owner's live maps, as mapSlots takes them.
 * -> the map, or null when they own no other
 */
export function nextMainMap(maps = [], now = new Date()) {
  const candidates = maps.filter((m) => !m.isDefault).sort(byQueue);
  return candidates.find((m) => !inGrace(m, now)) ?? candidates[0] ?? null;
}
