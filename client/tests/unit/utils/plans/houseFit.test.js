import { describe, expect, it } from 'vitest';
import { FILL_DROPS, FILL_LAYOUTS, FILL_MAX_SCALE, FILL_MIN_SCALE, SLIM_MAX_HEIGHT, fillFrame, fillPictureMin, fillShows } from '@/utils/plans/houseFit';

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

  // 30 Dec 2026, the user's wish: the album as a list has one "as wide and tall as a list item"
  it('takes a slim one for one list item: a box at most SLIM_MAX_HEIGHT tall and three times as wide', () => {
    expect(FILL_LAYOUTS).toContain('slim');
    for (const [w, h] of [[1198, 90], [846, 90], [576, 122], [600, SLIM_MAX_HEIGHT]]) expect(fillFrame(w, h).layout).toBe('slim');
    // Taller, or not wide enough: as before
    expect(fillFrame(717, SLIM_MAX_HEIGHT + 1).layout).toBe('strip');
    expect(fillFrame(250, 90).layout).toBe('strip');
    expect(fillFrame(1198, 90).scale).toBe(1);
    expect(fillFrame(846, 90).scale).toBe(0.85);
    expect(fillFrame(576, 122).scale).toBe(FILL_MIN_SCALE);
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
    for (const layout of ['column', 'row', 'strip', 'slim']) {
      expect(fillShows(layout, 99, 'hook')).toBe(true);
      expect(fillShows(layout, 99, 'cta')).toBe(true);
    }
    // A strip has no points: its kicker goes first
    expect(fillShows('strip', 1, 'kicker')).toBe(false);
    // A slim one, as a strip: the kicker, the numbers, then the line of info
    expect(FILL_DROPS.slim).toEqual(['kicker', 'stats', 'info']);
    expect(fillShows('slim', 2, 'stats')).toBe(false);
    expect(fillShows('slim', 2, 'info')).toBe(true);
  });
});

describe('fillPictureMin', () => {
  it('is a stamp’s size, never under 72px', () => {
    expect(fillPictureMin(1)).toBe(110);
    expect(fillPictureMin(FILL_MIN_SCALE)).toBe(72);
    expect(fillPictureMin(1.5)).toBe(165);
  });

  it('is a list photo’s in a slim one, whatever its scale', () => {
    expect(fillPictureMin(1, 'slim')).toBe(56);
    expect(fillPictureMin(FILL_MIN_SCALE, 'slim')).toBe(56);
    expect(fillPictureMin(1, 'strip')).toBe(110);
  });
});
