// The trips' advert drawn as a trip itself, filling any box (components/plans/HouseTripFill.jsx;
// 31 Dec 2026, the user's wish: each set of adverts in its own look): its example trip's stops as
// the trip page's map marks them, where its map is drawn, and the parts it leaves out where they
// don't fit. Pure.
import { projectToMap } from '@/utils/map/projection';

/**
 * The parts each layout leaves out, in turn, while the card's words don't fit: the route (the
 * planner's row of stops) first, the kicker, the compass rule, then the line of what it is. In a
 * slim one (one list item), the countdown's tag, the kicker and the line of what it is. The hook
 * and the button always stay; the map's open part goes last of all (`picture`).
 */
export const TRIP_DROPS = Object.freeze({
  column: Object.freeze(['route', 'kicker', 'rule', 'info']),
  row: Object.freeze(['route', 'kicker', 'rule', 'info']),
  strip: Object.freeze(['kicker', 'rule', 'info']),
  slim: Object.freeze(['tag', 'kicker', 'info']),
});

// Where each layout has the planner's route row and the countdown's tag: the route only in a
// column's and a row's card; the tag on the map's open part, but in a slim one's card
const ROUTE_LAYOUTS = Object.freeze(['column', 'row']);

/** Whether `part` shows in `layout` after `level` of its parts have been left out. */
export function tripShows(layout, level, part) {
  if (part === 'route' && !ROUTE_LAYOUTS.includes(layout)) return false;
  if (part === 'rule' && layout === 'slim') return false;
  const drops = TRIP_DROPS[layout] ?? TRIP_DROPS.column;
  const at = drops.indexOf(part);
  return at < 0 || at >= level;
}

/**
 * The smallest the map's open part may be, in CSS pixels, at `scale`: room for the pins, their
 * names and days. Its length along the card (a column's height, a row's width) and, across it,
 * the least it may be at all.
 */
export const tripAreaMin = (scale) => Math.max(96, Math.round(150 * scale));
export const TRIP_AREA_LEAST = 80;

/** How big the map's pins are drawn at the advert's `scale`: never smaller than reads. */
export const tripPinScale = (scale, layout) => (layout === 'slim' ? 0.8 : Math.min(1.25, Math.max(0.85, scale)));

/**
 * The example trip's stops (`[{ place, days, latitude, longitude }]`, the card's `tripPlan.stops`)
 * as the trip page's map marks them (utils/trips/tripStopSpots.js tripStopMarks): each one's
 * number, spot on the map (map units, projection.js), name and days. Stops with no spot are left out.
 */
export function tripPlanMarks(stops = []) {
  return stops
    .map((stop, at) => {
      const spot = projectToMap(stop.latitude, stop.longitude);
      if (!spot) return null;
      return { id: `stop-${at + 1}`, number: at + 1, x: spot.x, y: spot.y, exact: true, name: stop.place, label: stop.place, days: stop.days || null };
    })
    .filter(Boolean);
}

// The least of the map round the stops, in map units (the trip page's least is TRIP_MAP_MIN_SPAN's
// 60 × 40; more here, so the stops' country shows whole, with its neighbours)
export const TRIP_MAP_SPAN = Object.freeze([190, 125]);
// The least gap between one stop and the next, in CSS pixels at a pin's own size: a pin's width
// and a little, so no pin covers its neighbour and steps aside out of the route's order
export const TRIP_PIN_GAP = 30;
// The room kept clear round the stops inside the open part, in CSS pixels (a pin's half width
// either side, its height above)
const STOPS_EDGE = 24;

/**
 * Where the map is drawn for a box `width` × `height` (CSS pixels): the stops (`marks`) in the
 * middle of `area` ({ x, y, w, h }, CSS pixels from the box's top left: the map's open part, under
 * the countdown's tag), at least TRIP_MAP_SPAN of the map round them, but near enough that no stop
 * is under TRIP_PIN_GAP from the next (at `pinScale`, the pins' size), and far enough that every
 * stop is inside it; their pins a little lower, as each stands over its spot. With no area (the
 * card over it all) the box's middle. Returns the SVG's `viewBox`, the open part in map units
 * (`view`, so StopMarkers keeps the stops' names inside it) and map units to a CSS pixel
 * (`unitsPerPx`); null with no box or marks.
 */
export function tripMapFrame(marks, width, height, area = null, pinScale = 1) {
  if (!(width > 0 && height > 0) || !marks.length) return null;
  const xs = marks.map((mark) => mark.x);
  const ys = marks.map((mark) => mark.y);
  const [left, right, top, bottom] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const room = area && area.w > 0 && area.h > 0 ? area : { x: 0, y: 0, w: width, h: height };
  const spanX = Math.max(right - left, TRIP_MAP_SPAN[0]);
  const spanY = Math.max(bottom - top, TRIP_MAP_SPAN[1]);
  const fromSpan = Math.max(spanX / room.w, spanY / room.h);
  // The closest two stops in a row (two on one spot don't count: their pins step aside anyway)
  const gaps = marks.slice(1).map((mark, at) => Math.hypot(mark.x - marks[at].x, mark.y - marks[at].y)).filter((gap) => gap > 0.01);
  const clear = gaps.length ? Math.min(...gaps) / (TRIP_PIN_GAP * pinScale) : Infinity;
  const inside = Math.max((right - left) / Math.max(1, room.w - 2 * STOPS_EDGE * pinScale), (bottom - top) / Math.max(1, room.h - 2 * STOPS_EDGE * pinScale));
  const unitsPerPx = Math.max(inside, Math.min(fromSpan, clear));
  // The stops' middle a little under the open part's, so the pins over them sit in its middle
  const atX = room.x + room.w / 2;
  const atY = room.y + room.h / 2 + (area ? 14 * pinScale : 0);
  const x = (left + right) / 2 - atX * unitsPerPx;
  const y = (top + bottom) / 2 - atY * unitsPerPx;
  const round = (n) => Math.round(n * 100) / 100;
  return {
    viewBox: [x, y, width * unitsPerPx, height * unitsPerPx].map(round).join(' '),
    view: { x: round(x + room.x * unitsPerPx), y: round(y + room.y * unitsPerPx), w: round(room.w * unitsPerPx), h: round(room.h * unitsPerPx) },
    unitsPerPx,
  };
}
