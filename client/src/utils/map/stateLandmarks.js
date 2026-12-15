// Which state of a country's own map a spot is in, from the drawn shapes themselves (each state a
// `[data-state]` group of paths in CountryMapView), and so each state's landmarks: a state's card
// lists them (StatePopover; 15 Dec 2026, the user's wish).

// Looking round a spot in no state: 12 directions, out to the reach in five steps
const DIRECTIONS = 12;
const RINGS = [1 / 16, 1 / 8, 1 / 4, 1 / 2, 1];

/**
 * The state whose shape holds the point (x, y) on the map's canvas, or null: off the shore, or
 * where the browser can't test a point against a shape.
 */
export function stateAt(svg, x, y) {
  if (!svg || typeof DOMPoint === 'undefined') return null;
  const point = new DOMPoint(x, y);
  for (const group of svg.querySelectorAll('[data-state]')) {
    for (const path of group.querySelectorAll('path')) {
      if (typeof path.isPointInFill === 'function' && path.isPointInFill(point)) return group.getAttribute('data-state');
    }
  }
  return null;
}

/**
 * The state holding the point, else the nearest within `reach` canvas units, looking in rings
 * round it: a landmark on an island the outlines leave out, or just off the coast at the map's
 * detail (Liberty Island, off New York), is its nearest state's. Null when none is that close.
 */
export function stateNear(svg, x, y, reach) {
  const inside = stateAt(svg, x, y);
  if (inside || !(reach > 0)) return inside;
  for (const share of RINGS) {
    const r = reach * share;
    for (let i = 0; i < DIRECTIONS; i += 1) {
      const angle = (2 * Math.PI * i) / DIRECTIONS;
      const found = stateAt(svg, x + r * Math.cos(angle), y + r * Math.sin(angle));
      if (found) return found;
    }
  }
  return null;
}

/** Each state's landmarks, in the order given: a Map of state code → landmarks. `stateOf(landmark)` is its state, or null. */
export function landmarksByState(landmarks, stateOf) {
  const byState = new Map();
  for (const landmark of landmarks) {
    const state = stateOf(landmark);
    if (!state) continue;
    if (!byState.has(state)) byState.set(state, []);
    byState.get(state).push(landmark);
  }
  return byState;
}
