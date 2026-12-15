import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { landmarksByState, stateAt, stateNear } from '@/utils/map/stateLandmarks';

// Which state of a country's own map a spot is in, and so each state's landmarks (15 Dec 2026,
// the user's wish: a state's card lists them)

// Two states drawn as boxes: A from x 0 to 10, B from x 20 to 30 (y 0 to 10 for both)
function fakeMap() {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  const boxes = { A: [0, 10], B: [20, 30] };
  for (const [code, [from, to]] of Object.entries(boxes)) {
    const group = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    group.setAttribute('data-state', code);
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.isPointInFill = (point) => point.x >= from && point.x <= to && point.y >= 0 && point.y <= 10;
    group.appendChild(path);
    svg.appendChild(group);
  }
  return svg;
}

describe('stateAt and stateNear', () => {
  beforeEach(() => {
    vi.stubGlobal(
      'DOMPoint',
      class {
        constructor(x, y) {
          this.x = x;
          this.y = y;
        }
      },
    );
  });
  afterEach(() => vi.unstubAllGlobals());

  it('finds the state whose shape holds the spot, else none', () => {
    const svg = fakeMap();
    expect(stateAt(svg, 5, 5)).toBe('A');
    expect(stateAt(svg, 25, 5)).toBe('B');
    expect(stateAt(svg, 15, 5)).toBeNull();
    expect(stateAt(null, 5, 5)).toBeNull();
  });

  it('gives a spot just off the coast its nearest state, within the reach', () => {
    const svg = fakeMap();
    // 2 units right of A's edge, 8 from B's
    expect(stateNear(svg, 12, 5, 10)).toBe('A');
    // 2 units left of B's edge
    expect(stateNear(svg, 18, 5, 10)).toBe('B');
    // Too far out to sea for the reach, or no reach at all
    expect(stateNear(svg, 12, 50, 10)).toBeNull();
    expect(stateNear(svg, 12, 5, 0)).toBeNull();
    // Inside is inside, whatever the reach
    expect(stateNear(svg, 25, 5, 10)).toBe('B');
  });

  it('finds nothing where the browser can’t test a point against a shape', () => {
    vi.unstubAllGlobals();
    vi.stubGlobal('DOMPoint', undefined);
    expect(stateAt(fakeMap(), 5, 5)).toBeNull();
  });
});

describe('landmarksByState', () => {
  it('groups the landmarks by state in the order given, leaving out those in none', () => {
    const landmarks = [
      { id: 1, state: 'A' },
      { id: 2, state: null },
      { id: 3, state: 'B' },
      { id: 4, state: 'A' },
    ];
    const byState = landmarksByState(landmarks, (l) => l.state);
    expect(byState.get('A').map((l) => l.id)).toEqual([1, 4]);
    expect(byState.get('B').map((l) => l.id)).toEqual([3]);
    expect(byState.size).toBe(2);
  });
});
