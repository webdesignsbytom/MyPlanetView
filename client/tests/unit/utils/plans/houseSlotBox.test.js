import { describe, expect, it } from 'vitest';
import { HOUSE_SLOT_KINDS, houseSlotBox } from '@/utils/plans/houseSlotBox';

const DESKTOP = { width: 1440, height: 900 };
const TABLET = { width: 810, height: 1080 };
const PHONE = { width: 412, height: 915 };
const SIDEWAYS = { width: 863, height: 360 };

// 29 Dec 2026, the user's sizes (docs/adverts/PLACEMENTS.md section 3)
describe('houseSlotBox', () => {
  it('knows the three galleries', () => {
    expect(HOUSE_SLOT_KINDS).toEqual(['country', 'trip', 'album']);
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
