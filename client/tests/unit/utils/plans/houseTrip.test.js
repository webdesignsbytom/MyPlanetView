// The trips' advert drawn as a trip itself (31 Dec 2026, the user’s wish: each set of adverts in
// its own look): src/utils/plans/houseTrip.js
import { describe, expect, it } from 'vitest';
import { TRIP_DROPS, TRIP_MAP_SPAN, TRIP_PIN_GAP, tripAreaMin, tripMapFrame, tripPinScale, tripPlanMarks, tripShows } from '@/utils/plans/houseTrip';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';
import { projectToMap } from '@/utils/map/projection';

const STOPS = HOUSE_CARDS.trips.tripPlan.stops;

// Where a stop’s spot is drawn, in CSS pixels from the box’s top left, for a frame
const onScreen = (frame, mark) => {
  const [x, y] = frame.viewBox.split(' ').map(Number);
  return { x: (mark.x - x) / frame.unitsPerPx, y: (mark.y - y) / frame.unitsPerPx };
};

describe('tripShows', () => {
  it('leaves the route out first, then the kicker, the gold swash and the line of what it is; the hook and button are never listed', () => {
    expect(TRIP_DROPS.column).toEqual(['route', 'kicker', 'rule', 'info']);
    for (const drops of Object.values(TRIP_DROPS)) {
      expect(drops).not.toContain('hook');
      expect(drops).not.toContain('cta');
    }
    expect(tripShows('column', 0, 'route')).toBe(true);
    expect(tripShows('column', 1, 'route')).toBe(false);
    expect(tripShows('column', 1, 'kicker')).toBe(true);
    expect(tripShows('column', 4, 'info')).toBe(false);
    expect(tripShows('column', 4, 'hook')).toBe(true);
  });

  it('draws the route only in a column and a row, the swash never in a slim one, whose tag goes first', () => {
    expect(tripShows('row', 0, 'route')).toBe(true);
    expect(tripShows('strip', 0, 'route')).toBe(false);
    expect(tripShows('slim', 0, 'route')).toBe(false);
    expect(tripShows('slim', 0, 'rule')).toBe(false);
    expect(tripShows('slim', 0, 'tag')).toBe(true);
    expect(tripShows('slim', 1, 'tag')).toBe(false);
    expect(tripShows('slim', 1, 'kicker')).toBe(true);
  });
});

describe('tripPlanMarks', () => {
  it('marks each stop as the trip page’s map does: its number, its spot on the map, its name and days', () => {
    const marks = tripPlanMarks(STOPS);
    expect(marks).toHaveLength(STOPS.length);
    marks.forEach((mark, at) => {
      expect(mark.number).toBe(at + 1);
      expect(mark.label).toBe(STOPS[at].place);
      expect(mark.days).toBe(STOPS[at].days);
      expect({ x: mark.x, y: mark.y }).toEqual(projectToMap(STOPS[at].latitude, STOPS[at].longitude));
    });
  });

  it('leaves out a stop with no spot on the map, and has none for no stops', () => {
    expect(tripPlanMarks([{ place: 'Nowhere', days: '1 Apr', latitude: 200, longitude: 0 }])).toEqual([]);
    expect(tripPlanMarks()).toEqual([]);
  });
});

describe('tripMapFrame', () => {
  const marks = tripPlanMarks(STOPS);

  it('puts the stops in the middle of the open part, inside it, the map round them at least TRIP_MAP_SPAN', () => {
    const area = { x: 12, y: 80, w: 536, h: 300 };
    const frame = tripMapFrame(marks, 560, 760, area, 1);
    const spots = marks.map((mark) => onScreen(frame, mark));
    const middle = (Math.min(...spots.map((s) => s.x)) + Math.max(...spots.map((s) => s.x))) / 2;
    expect(Math.abs(middle - (area.x + area.w / 2))).toBeLessThan(1);
    for (const spot of spots) {
      expect(spot.x).toBeGreaterThan(area.x);
      expect(spot.x).toBeLessThan(area.x + area.w);
      expect(spot.y).toBeGreaterThan(area.y);
      expect(spot.y).toBeLessThan(area.y + area.h);
    }
    // Room here: the stops' country with its neighbours
    expect(area.w * frame.unitsPerPx).toBeGreaterThanOrEqual(TRIP_MAP_SPAN[0] - 0.01);
    // The open part in map units, for StopMarkers to keep the names in
    expect(frame.view.w).toBeCloseTo(area.w * frame.unitsPerPx, 1);
    expect(frame.view.h).toBeCloseTo(area.h * frame.unitsPerPx, 1);
  });

  it('draws the whole box, the viewBox the box’s shape, so nothing stretches', () => {
    const frame = tripMapFrame(marks, 980, 560, { x: 500, y: 60, w: 470, h: 490 }, 1);
    const [, , w, h] = frame.viewBox.split(' ').map(Number);
    expect(w / h).toBeCloseTo(980 / 560, 2);
  });

  it('comes near enough in a small open part that no pin covers the next one', () => {
    const pinScale = tripPinScale(0.3, 'slim');
    const frame = tripMapFrame(marks, 1198, 90, { x: 5, y: 5, w: 193, h: 80 }, pinScale);
    const spots = marks.map((mark) => onScreen(frame, mark));
    for (let at = 1; at < spots.length; at++) {
      expect(Math.hypot(spots[at].x - spots[at - 1].x, spots[at].y - spots[at - 1].y)).toBeGreaterThanOrEqual(TRIP_PIN_GAP * pinScale - 0.5);
    }
  });

  it('keeps every stop inside even a narrow open part', () => {
    const area = { x: 8, y: 60, w: 120, h: 200 };
    const frame = tripMapFrame(marks, 136, 400, area, 0.85);
    for (const spot of marks.map((mark) => onScreen(frame, mark))) {
      expect(spot.x).toBeGreaterThanOrEqual(area.x);
      expect(spot.x).toBeLessThanOrEqual(area.x + area.w);
    }
  });

  it('centres on the box with no open part, and is null with no box or no stops', () => {
    const frame = tripMapFrame(marks, 400, 300, null);
    expect(frame.view).toMatchObject({ w: expect.any(Number), h: expect.any(Number) });
    expect(tripMapFrame([], 400, 300)).toBeNull();
    expect(tripMapFrame(marks, 0, 300)).toBeNull();
  });
});

describe('sizes', () => {
  it('draws the pins never smaller than reads, smaller in a list item', () => {
    expect(tripPinScale(0.62, 'column')).toBe(0.85);
    expect(tripPinScale(1, 'row')).toBe(1);
    expect(tripPinScale(1.6, 'column')).toBe(1.25);
    expect(tripPinScale(1, 'slim')).toBe(0.8);
  });

  it('keeps the open part big enough for the pins, growing with the box', () => {
    expect(tripAreaMin(0.62)).toBe(96);
    expect(tripAreaMin(1)).toBe(150);
  });
});
