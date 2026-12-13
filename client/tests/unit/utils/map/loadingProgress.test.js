// @vitest-environment node
// The map's loading bar's rules (src/utils/map/loadingProgress.js; 8 Dec 2026, the user's wish):
// how full it is, by the clock and by the loading screen's jobs.
import { describe, expect, it, vi } from 'vitest';
import { CREEP_MS, CREEP_TOP, JOBS_FROM, barShare, createLoadingProgress } from '@/utils/map/loadingProgress';

describe('barShare', () => {
  it('creeps on by the clock, quickly at first, then ever more slowly, never quite full', () => {
    expect(barShare(0)).toBe(0);
    expect(barShare(CREEP_MS)).toBeCloseTo(CREEP_TOP * (1 - Math.exp(-1)), 5);
    const steps = [500, 1000, 2000, 4000, 8000, 16000].map((ms) => barShare(ms));
    steps.slice(1).forEach((share, i) => expect(share).toBeGreaterThan(steps[i]));
    // The first second moves it further than the eighth
    expect(barShare(1000) - barShare(0)).toBeGreaterThan(barShare(8000) - barShare(7000));
    expect(barShare(60 * 60 * 1000)).toBeLessThanOrEqual(CREEP_TOP);
  });

  it('fills the rest of the bar with the jobs as they come in', () => {
    expect(barShare(0, 0)).toBe(JOBS_FROM);
    expect(barShare(0, 0.5)).toBeCloseTo(JOBS_FROM + (1 - JOBS_FROM) / 2, 5);
    expect(barShare(0, 1)).toBe(1);
    // Out of range is held in it
    expect(barShare(0, 2)).toBe(1);
    expect(barShare(0, -1)).toBe(JOBS_FROM);
    // Whichever is further on: a slow job leaves the clock to move it
    expect(barShare(20000, 0)).toBe(barShare(20000));
  });

  it('never goes back, a clock gone back included', () => {
    expect(barShare(1000, null, 0.7)).toBe(0.7);
    expect(barShare(-5000)).toBe(0);
    expect(barShare(-5000, null, 0.4)).toBe(0.4);
  });
});

describe('createLoadingProgress', () => {
  it('is the share of the jobs in, telling whoever follows it', () => {
    const progress = createLoadingProgress();
    const heard = vi.fn();
    progress.subscribe(heard);
    // Nothing counted until a set starts: the bar creeps on by the clock meanwhile
    expect(progress.get()).toBeNull();
    progress.start('map-1', [0, 1, 'badges', 'oneShots']);
    expect(progress.get()).toBe(0);
    progress.done(0);
    expect(progress.get()).toBe(0.25);
    progress.done('badges');
    expect(progress.get()).toBe(0.5);
    expect(heard).toHaveBeenCalledTimes(3);
    // One already in, or one not in the set, changes nothing
    progress.done(0);
    progress.done('elsewhere');
    expect(progress.get()).toBe(0.5);
    expect(heard).toHaveBeenCalledTimes(3);
    progress.done(1);
    progress.done('oneShots');
    expect(progress.get()).toBe(1);
  });

  it('keeps what’s in when the same map’s jobs start again, and starts afresh for another map', () => {
    const progress = createLoadingProgress();
    progress.start('map-1', [0, 1, 'badges']);
    progress.done('badges');
    progress.done(0);
    progress.start('map-1', [0, 1, 2, 'badges']);
    expect(progress.get()).toBe(0.5);
    progress.start('map-2', [0, 'badges']);
    expect(progress.get()).toBe(0);
    // Nothing to wait on is nothing in yet
    progress.start('map-3', []);
    expect(progress.get()).toBe(0);
  });

  // The map's one loading screen gone, the next load (another map) counts afresh, the same
  // map's included
  it('counts nothing again once reset', () => {
    const progress = createLoadingProgress();
    progress.start('map-1', [0, 'badges']);
    progress.done(0);
    progress.done('badges');
    expect(progress.get()).toBe(1);
    progress.reset();
    expect(progress.get()).toBeNull();
    progress.start('map-1', [0, 'badges']);
    expect(progress.get()).toBe(0);
  });
});
