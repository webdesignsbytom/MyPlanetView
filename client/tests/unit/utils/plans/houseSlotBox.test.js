import { describe, expect, it, vi } from 'vitest';
import { CARD_ADVERT_EVERY, HOUSE_SLOT_KINDS, cardSlotsAfter, houseSlotBox, photosBeside, slotsAtRowEnds } from '@/utils/plans/houseSlotBox';

const DESKTOP = { width: 1440, height: 900 };
const TABLET = { width: 810, height: 1080 };
const PHONE = { width: 412, height: 915 };
const SIDEWAYS = { width: 863, height: 360 };

// 29 Dec 2026, the user's sizes (docs/adverts/PLACEMENTS.md section 3)
describe('houseSlotBox', () => {
  it('knows the three galleries, the album as a list and the album’s cards', () => {
    expect(HOUSE_SLOT_KINDS).toEqual(['country', 'trip', 'album', 'list', 'cards']);
  });

  // 30 Dec 2026, the user's wish: "one as wide and tall as a list item"
  it('gives the album as a list one list item, the full width and one row tall, on every screen', () => {
    expect(houseSlotBox({ kind: 'list', cols: 1, pitch: 100, gap: 10, viewport: DESKTOP })).toEqual({ span: 1, full: true, rows: 1, height: 90 });
    expect(houseSlotBox({ kind: 'list', cols: 1, pitch: 132, gap: 10, viewport: TABLET })).toEqual({ span: 1, full: true, rows: 1, height: 122 });
    expect(houseSlotBox({ kind: 'list', cols: 1, pitch: 100, gap: 10, viewport: PHONE }).height).toBe(90);
    expect(houseSlotBox({ kind: 'list', cols: 1, pitch: 100, gap: 10, viewport: SIDEWAYS }).height).toBe(90);
  });

  it('gives the album’s cards two cards wide and one tall, one wide and two tall on a phone or in one column, none on a phone on its side', () => {
    expect(houseSlotBox({ kind: 'cards', cols: 5, pitch: 269, gap: 12, viewport: DESKTOP })).toEqual({ span: 2, full: false, rows: 1, height: 257 });
    expect(houseSlotBox({ kind: 'cards', cols: 2, pitch: 145, gap: 10, viewport: PHONE })).toEqual({ span: 1, full: false, rows: 2, height: 280 });
    expect(houseSlotBox({ kind: 'cards', cols: 1, pitch: 306, gap: 10, viewport: TABLET })).toEqual({ span: 1, full: true, rows: 2, height: 602 });
    expect(houseSlotBox({ kind: 'cards', cols: 4, pitch: 145, viewport: SIDEWAYS })).toBeNull();
  });

  it('gives a country’s gallery the full row, two rows tall, three in a narrow panel', () => {
    expect(houseSlotBox({ kind: 'country', cols: 3, pitch: 220, listWidth: 659, viewport: DESKTOP })).toEqual({ span: 3, full: true, rows: 2, height: 440 });
    expect(houseSlotBox({ kind: 'country', cols: 3, pitch: 112, gap: 0, listWidth: 336, viewport: TABLET })).toEqual({ span: 3, full: true, rows: 3, height: 336 });
  });

  it('gives a trip’s gallery half the row, four rows tall, three of four photos on a tablet held upright', () => {
    expect(houseSlotBox({ kind: 'trip', cols: 6, pitch: 171, gap: 3, viewport: DESKTOP })).toEqual({ span: 3, full: false, rows: 4, height: 681 });
    expect(houseSlotBox({ kind: 'trip', cols: 4, pitch: 170, viewport: TABLET })).toEqual({ span: 3, full: false, rows: 4, height: 680 });
  });

  it('gives the album half the row as tall as it shows, at most a trip’s height, and the full row four tall at three across', () => {
    expect(houseSlotBox({ kind: 'album', cols: 6, pitch: 150, viewport: DESKTOP, visibleHeight: 616 })).toEqual({ span: 3, full: false, rows: 4, height: 600 });
    expect(houseSlotBox({ kind: 'album', cols: 6, pitch: 150, viewport: DESKTOP, visibleHeight: 2000 }).rows).toBe(4);
    expect(houseSlotBox({ kind: 'album', cols: 8, pitch: 150, viewport: DESKTOP, visibleHeight: 200 })).toEqual({ span: 4, full: false, rows: 2, height: 300 });
    expect(houseSlotBox({ kind: 'album', cols: 3, pitch: 144, viewport: TABLET, visibleHeight: 900 })).toEqual({ span: 3, full: true, rows: 4, height: 576 });
  });

  it('gives a phone the full row, the rows nearest half the screen, a trip one more', () => {
    const country = houseSlotBox({ kind: 'country', cols: 3, pitch: 123, viewport: PHONE });
    expect(country).toEqual({ span: 3, full: true, rows: 3, height: 369 });
    expect(houseSlotBox({ kind: 'trip', cols: 3, pitch: 110, viewport: PHONE }).rows).toBe(5);
  });

  it('on a phone on its side, fills the full row as tall as the gallery shows, and the album has none', () => {
    expect(houseSlotBox({ kind: 'country', cols: 6, pitch: 120, viewport: SIDEWAYS, visibleHeight: 297 })).toEqual({ span: 6, full: true, rows: 1, height: 281 });
    expect(houseSlotBox({ kind: 'trip', cols: 6, pitch: 120, viewport: SIDEWAYS, visibleHeight: 100 }).height).toBe(160);
    expect(houseSlotBox({ kind: 'album', cols: 6, pitch: 120, viewport: SIDEWAYS, visibleHeight: 297 })).toBeNull();
  });

  it('has no box before the grid can be measured, or for a gallery it doesn’t know', () => {
    expect(houseSlotBox({ kind: 'country', cols: 0, pitch: 100, viewport: DESKTOP })).toBeNull();
    expect(houseSlotBox({ kind: 'country', cols: 3, pitch: 0, viewport: DESKTOP })).toBeNull();
    expect(houseSlotBox({ kind: 'country', cols: 3, pitch: 100 })).toBeNull();
    expect(houseSlotBox({ kind: 'scrapbook', cols: 3, pitch: 100, viewport: DESKTOP })).toBeNull();
  });
});

describe('slotsAtRowEnds', () => {
  const places = (after) => Object.fromEntries(after);

  it('puts a slot after every so many photos where that ends a row', () => {
    expect(places(slotsAtRowEnds({ sizes: [30], every: 12, cols: 6 }))).toEqual({ 11: [0], 23: [1] });
  });

  it('moves a slot on to the end of its photo’s row where the rows aren’t a multiple (five across)', () => {
    // The 12th photo is the 2nd of the third row: the slot after the 15th, the next 12 photos on
    expect(places(slotsAtRowEnds({ sizes: [30], every: 12, cols: 5 }))).toEqual({ 14: [0], 29: [1] });
  });

  it('counts along the whole gallery under its headings, a heading’s end ending its last row', () => {
    // Headings of 4, 10 and 20 photos, six across: the 12th photo is the 8th of the second (its
    // last row), the 24th the 10th of the third
    expect(places(slotsAtRowEnds({ sizes: [4, 10, 20], every: 12, cols: 6 }))).toEqual({ 13: [0], 25: [1] });
  });

  it('puts each slot straight after its photo before the columns are measured, and none without an every', () => {
    expect(places(slotsAtRowEnds({ sizes: [4, 10], every: 3 }))).toEqual({ 2: [0], 5: [1], 8: [2], 11: [3] });
    expect(slotsAtRowEnds({ sizes: [30], every: null, cols: 6 }).size).toBe(0);
  });

  it('keeps every slot due in one row, in order', () => {
    expect(places(slotsAtRowEnds({ sizes: [8], every: 2, cols: 6 }))).toEqual({ 5: [0, 1, 2], 7: [3] });
  });
});

describe('cardSlotsAfter', () => {
  const places = (after) => Object.fromEntries(after);

  it('puts our advert at the end of the second row of cards, then every 12 cards, as far as there are cards', () => {
    expect(CARD_ADVERT_EVERY).toBe(12);
    // Five across, two wide: after the 8th card (the second row's last three places), then the 20th
    expect(places(cardSlotsAfter({ count: 25, cols: 5, span: 2 }))).toEqual({ 8: 0, 20: 1 });
    // A phone: two across, one wide two tall: after the 3rd
    expect(places(cardSlotsAfter({ count: 16, cols: 2, span: 1 }))).toEqual({ 3: 0, 15: 1 });
    // One column: after the first
    expect(places(cardSlotsAfter({ count: 4, cols: 1, span: 1 }))).toEqual({ 1: 0 });
  });

  it('has none where there’s no second row to end, or no box yet', () => {
    expect(cardSlotsAfter({ count: 7, cols: 5, span: 2 }).size).toBe(0);
    expect(cardSlotsAfter({ count: 20, cols: 0, span: 2 }).size).toBe(0);
  });
});

// 29 Dec 2026, the user: the photos beside a half-row advert don't count towards the next, so
// adverts never come one under another
describe('slotsAtRowEnds with photos beside our advert', () => {
  const places = (after) => Object.fromEntries(after);

  it('counts the next 12 from after the photos beside it (a trip on a computer: twelve beside)', () => {
    const besideOf = vi.fn(() => 12);
    expect(places(slotsAtRowEnds({ sizes: [60], every: 12, cols: 6, besideOf }))).toEqual({ 11: [0], 35: [1], 59: [2] });
    expect(besideOf).toHaveBeenCalledWith(0, 11);
  });

  it('stops leaving photos out where a heading starts a list of its own', () => {
    expect(places(slotsAtRowEnds({ sizes: [14, 20], every: 12, cols: 6, besideOf: () => 12 }))).toEqual({ 11: [0], 25: [1] });
  });

  it('leaves none out for a travel offer’s cell, or an advert across the whole row', () => {
    expect(places(slotsAtRowEnds({ sizes: [30], every: 12, cols: 6, besideOf: () => 0 }))).toEqual({ 11: [0], 23: [1] });
  });

  it('knows how many photos fit beside a box', () => {
    expect(photosBeside({ span: 3, full: false, rows: 4, cols: 6 })).toBe(12);
    expect(photosBeside({ span: 3, full: false, rows: 4, cols: 4 })).toBe(4);
    expect(photosBeside({ span: 2, full: false, rows: 3, cols: 5 })).toBe(9);
    expect(photosBeside({ span: 3, full: true, rows: 2, cols: 3 })).toBe(0);
    expect(photosBeside(null)).toBe(0);
    expect(photosBeside({ span: 3, full: false, rows: 4 })).toBe(0);
  });
});
