import { describe, expect, it } from 'vitest';
import { FILL_DROPS, FILL_MAX_SCALE, FILL_MIN_SCALE, fillFrame, fillPictureMin, fillShows } from '@/utils/plans/houseFit';

// 29 Dec 2026, the user's wish: every advert fits every box it can appear in (docs/adverts/PLACEMENTS.md)
describe('fillFrame', () => {
  it('waits for a measured box', () => {
    expect(fillFrame(0, 300)).toBeNull();
    expect(fillFrame(300, undefined)).toBeNull();
  });

  it('takes a strip for a box twice as wide as tall: every box on a phone on its side', () => {
    for (const [w, h] of [[717, 281], [733, 344], [829, 282], [859, 293], [863, 360], [821, 231]]) expect(fillFrame(w, h).layout).toBe('strip');
  });

  it('takes a row for a wide box, a column for the rest', () => {
    for (const [w, h] of [[659, 439], [1440, 900], [854, 561], [423, 257], [506, 309]]) expect(fillFrame(w, h).layout).toBe('row');
    for (const [w, h] of [[378, 753], [370, 370], [511, 681], [726, 857], [180, 280], [236, 602], [338, 312]]) expect(fillFrame(w, h).layout).toBe('column');
  });

  it('scales the lettering with the box, within what reads', () => {
    expect(fillFrame(180, 280).scale).toBe(FILL_MIN_SCALE);
    expect(fillFrame(560, 760).scale).toBe(1);
    expect(fillFrame(810, 1080).scale).toBe(1.42);
    expect(fillFrame(1440, 900).scale).toBe(1.47);
    expect(fillFrame(4000, 3000).scale).toBe(FILL_MAX_SCALE);
  });
});

describe('fillShows', () => {
  it('leaves parts out in turn, least needed first, never the hook or the button', () => {
    expect(FILL_DROPS.column).toEqual(['points', 'kicker', 'corner', 'info', 'stats']);
    expect(['points', 'kicker', 'info', 'stats'].every((part) => fillShows('column', 0, part))).toBe(true);
    expect(fillShows('column', 1, 'points')).toBe(false);
    expect(fillShows('column', 1, 'kicker')).toBe(true);
    expect(fillShows('column', 4, 'info')).toBe(false);
    expect(fillShows('column', 4, 'stats')).toBe(true);
    expect(fillShows('column', 5, 'stats')).toBe(false);
    for (const layout of ['column', 'row', 'strip']) {
      expect(fillShows(layout, 99, 'hook')).toBe(true);
      expect(fillShows(layout, 99, 'cta')).toBe(true);
    }
    // A strip has no points: its kicker goes first
    expect(fillShows('strip', 1, 'kicker')).toBe(false);
  });
});

describe('fillPictureMin', () => {
  it('is a stamp’s size, never under 72px', () => {
    expect(fillPictureMin(1)).toBe(110);
    expect(fillPictureMin(FILL_MIN_SCALE)).toBe(72);
    expect(fillPictureMin(1.5)).toBe(165);
  });
});
