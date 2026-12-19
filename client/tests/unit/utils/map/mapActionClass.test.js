// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { mapActionClass } from '@/utils/map/mapActionClass';

describe('mapActionClass', () => {
  it('is the compact poster button by default', () => {
    const classes = mapActionClass();
    expect(classes).toContain('btn-poster');
    expect(classes).toContain('[--btn-size:1.0625rem]');
    expect(classes).toContain('[--btn-pad-y:0.375rem]');
  });

  // 15 Dec 2026, the user's report: a label on two lines ("Print or download") had too much leading
  it('sets a label on two lines close, keeping a one-line button 2rem tall inside', () => {
    const classes = mapActionClass();
    const rem = (name) => Number(classes.match(new RegExp(`\\[--btn-${name}:([0-9.]+)rem\\]`))[1]);
    expect(rem('leading')).toBe(1.25);
    expect(rem('leading') + 2 * rem('pad-y')).toBe(2);
  });

  it('is parchment when quiet and red when it deletes, the same size each time', () => {
    expect(mapActionClass({ quiet: true })).toContain('btn-paper');
    expect(mapActionClass({ danger: true })).toContain('btn-danger');
    expect(mapActionClass({ quiet: true, danger: true })).toContain('btn-danger');
    const size = (c) => c.replace(/btn-(poster|paper|danger)/, '');
    expect(size(mapActionClass({ quiet: true }))).toBe(size(mapActionClass()));
    expect(size(mapActionClass({ danger: true }))).toBe(size(mapActionClass()));
  });

  // 19 Dec 2026, the user's wishes for the statistics panel's grid of buttons
  it('can fix the icon at the left', () => {
    const classes = mapActionClass({ quiet: true, iconStart: true });
    expect(classes).toContain('grid-cols-[1.25rem_minmax(0,1fr)]');
    expect(classes).not.toContain('justify-center');
    // Without it, as before
    expect(mapActionClass({ quiet: true })).toContain('grid-flow-col justify-center');
  });

  // 19 Dec 2026, the user's wish: "drop any 17 to 15 and any 15 to 13.5" on a phone, first for the
  // statistics panel's buttons, then for every map panel's: the size 17px becomes 15px there
  it('makes the lettering a size smaller on a phone, every look and layout alike', () => {
    for (const options of [{}, { quiet: true }, { danger: true }, { quiet: true, iconStart: true }]) {
      expect(mapActionClass(options)).toContain('[--btn-size:1.0625rem] phone:[--btn-size:0.9375rem]');
    }
  });

  // 19 Dec 2026, the user's design of the Strings panel: its buttons compact on every screen
  // and "icons too small, text too big"
  it('can make the lettering small on every screen, and the icon at the start bigger than it', () => {
    const classes = mapActionClass({ small: true });
    expect(classes).toContain('[--btn-size:0.8125rem]');
    expect(classes).not.toContain('1.0625rem');
    expect(classes).not.toContain('phone:');
    const big = mapActionClass({ small: true, iconStart: true, bigIcon: true });
    expect(big).toContain('grid-cols-[1.5rem_minmax(0,1fr)]');
    expect(big).toContain('[&>svg]:size-6');
    // Only with the icon at the start
    expect(mapActionClass({ bigIcon: true })).not.toContain('size-6');
  });
});
