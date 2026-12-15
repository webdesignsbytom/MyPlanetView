/**
 * The map's own people among its travellers (15 Dec 2026, the user's wish: "this is mayas personal
 * map, its already known all of these are with maya"): a copy of the server's
 * utils/mapPeople.js for the mock, compared by a test. A solo map's one traveller and a couple's
 * two, and on a family map those linked to its owner or a co-owner. The map reply's and a trip's travellers carry it as
 * `ownsMap`; `othersOnMap` is who a moment can be "with".
 *
 * `travellers`: `[{ id, userId }]`; returns a Set of their ids.
 */
export function mapOwnTravellerIds(travellers, { groupType, ownerId, coOwnerIds = [] }) {
  if (groupType === 'SOLO' || groupType === 'COUPLE') return new Set(travellers.map((traveller) => traveller.id));
  const owners = new Set([ownerId, ...coOwnerIds].filter(Boolean));
  return new Set(travellers.filter((traveller) => traveller.userId && owners.has(traveller.userId)).map((traveller) => traveller.id));
}

/** The travellers a moment can be "with": all but the map's own people (`ownsMap`). */
export const othersOnMap = (travellers = []) => travellers.filter((traveller) => !traveller.ownsMap);
