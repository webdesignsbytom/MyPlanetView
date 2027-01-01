// Whether a map is in a transfer's grace period (docs/API.md "Map limits"), so the map page tells
// its owner it was handed to them and needs paying for once `graceUntil` has passed (MapPlanBanner).
// The server sends the date only while the grace is what keeps the map on its owner's plan (never
// for a map with room on it anyway, nor the main map; utils/mapSlots.js graceIds), and the main map
// is left out here too, as it's always on the plan (2 Jan 2027, the browser test run's findings 41
// and 42: maps on the plan were said to need paying for). `now` in ms.
export const inTransferGrace = (map, now = Date.now()) =>
  Boolean(map?.graceUntil) && !map.isDefault && new Date(map.graceUntil).getTime() > now;
