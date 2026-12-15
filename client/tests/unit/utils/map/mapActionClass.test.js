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
});
