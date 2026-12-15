/**
 * The map's own people among its travellers (15 Dec 2026, the user's wish: "this is mayas personal
 * map, its already known all of these are with maya"): a solo map's one traveller and a couple's
 * two, whoever they're linked to (a couple travels together, as its one set of badges says), and
 * on a family map those linked to its owner or a co-owner. A moment never says it was "with"
 * them, and its form never offers them, as every moment on the map is theirs already; the
 * people a moment is "with" are the rest (a family's children).
 * The map reply's and a trip's travellers carry it as `ownsMap`. The client's mock copies it
 * (client/src/utils/map/mapPeople.js), compared by a test.
 *
 * `travellers`: `[{ id, userId }]`; returns a Set of their ids.
 */
export function mapOwnTravellerIds(travellers, { groupType, ownerId, coOwnerIds = [] }) {
  if (groupType === 'SOLO' || groupType === 'COUPLE') return new Set(travellers.map((traveller) => traveller.id));
  const owners = new Set([ownerId, ...coOwnerIds].filter(Boolean));
  return new Set(travellers.filter((traveller) => traveller.userId && owners.has(traveller.userId)).map((traveller) => traveller.id));
}
