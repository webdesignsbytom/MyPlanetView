// The photo spread adverts' rules (31 Dec 2026, the user, of the map and trip adverts: "try some new
// versions", showing the home page's top): src/utils/plans/houseSpread.js
import { describe, expect, it } from 'vitest';
import { SPREAD_ASPECT, SPREAD_DROPS, spreadEdge, spreadMinWidth, spreadShows, spreadSize } from '@/utils/plans/houseSpread';

describe('houseSpread', () => {
  it('leaves out the tickets first, then what it is, the kicker and the swash, never the hook', () => {
    for (const layout of ['column', 'row', 'strip', 'slim']) {
      expect(SPREAD_DROPS[layout]).toEqual(['tickets', 'info', 'kicker', 'swash']);
      expect(Object.isFrozen(SPREAD_DROPS[layout])).toBe(true);
    }
    expect(spreadShows('column', 0, 'tickets')).toBe(true);
    expect(spreadShows('column', 1, 'tickets')).toBe(false);
    expect(spreadShows('column', 1, 'info')).toBe(true);
    expect(spreadShows('row', 2, 'info')).toBe(false);
    expect(spreadShows('row', 3, 'kicker')).toBe(false);
    expect(spreadShows('row', 3, 'swash')).toBe(true);
    expect(spreadShows('row', 4, 'swash')).toBe(false);
    expect(spreadShows('column', 4, 'hook')).toBe(true);
  });

  it('never has the tickets in a strip, and only the hook in one list item', () => {
    expect(spreadShows('strip', 0, 'tickets')).toBe(false);
    expect(spreadShows('strip', 0, 'info')).toBe(true);
    for (const part of ['tickets', 'info', 'kicker', 'swash']) expect(spreadShows('slim', 0, part)).toBe(false);
    expect(spreadShows('slim', 0, 'hook')).toBe(true);
  });

  it('sizes the spread as big as fits in its shape, with room round it for the stamps', () => {
    expect(SPREAD_ASPECT).toBe(5 / 4);
    // Wide room: the height decides (0.9 of it)
    expect(spreadSize(1000, 400)).toEqual({ width: 450, height: 360 });
    // Tall room: the width decides (0.92 of it)
    expect(spreadSize(400, 1000)).toEqual({ width: 368, height: 294 });
    expect(spreadSize(0, 400)).toBeNull();
    expect(spreadSize(400, 0)).toBeNull();
    expect(spreadSize(Number.NaN, 400)).toBeNull();
  });

  it('wants the spread at least 150 across, more as the lettering grows, and 64 in a list item', () => {
    expect(spreadMinWidth(1, 'row')).toBe(240);
    expect(spreadMinWidth(0.5, 'column')).toBe(150);
    expect(spreadMinWidth(1.5, 'strip')).toBe(360);
    expect(spreadMinWidth(1.5, 'slim')).toBe(64);
  });

  it("gives a print the home page's white edge, 14 on its 640, never under 3", () => {
    expect(spreadEdge(640)).toBe(14);
    expect(spreadEdge(320)).toBe(7);
    expect(spreadEdge(60)).toBe(3);
  });
});
