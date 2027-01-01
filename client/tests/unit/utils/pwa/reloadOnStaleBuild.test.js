import { describe, expect, it, vi } from 'vitest';
import { STALE_RELOAD_GAP_MS, listenForStaleBuild, reloadForStaleBuild } from '@/utils/pwa/reloadOnStaleBuild';

// A tab left open on an older build reloads once when a page's code is gone (31 Dec 2026, the
// audit's OPS-2)
const memoryStorage = () => {
  const items = new Map();
  return { getItem: (key) => items.get(key) ?? null, setItem: (key, value) => items.set(key, String(value)) };
};
const START = 1_000_000;

describe('reloadForStaleBuild', () => {
  it('reloads once, and not again within a minute (a real fault shows the error screen)', () => {
    const storage = memoryStorage();
    const reload = vi.fn();
    expect(reloadForStaleBuild({ storage, reload, online: true, now: START })).toBe(true);
    expect(reloadForStaleBuild({ storage, reload, online: true, now: START + 5_000 })).toBe(false);
    expect(reload).toHaveBeenCalledTimes(1);
    // A minute on, a newer build again: one more reload
    expect(reloadForStaleBuild({ storage, reload, online: true, now: START + STALE_RELOAD_GAP_MS + 1 })).toBe(true);
    expect(reload).toHaveBeenCalledTimes(2);
  });

  it('leaves it to the error screen when offline (it reloads when back online)', () => {
    const reload = vi.fn();
    expect(reloadForStaleBuild({ storage: memoryStorage(), reload, online: false, now: START })).toBe(false);
    expect(reload).not.toHaveBeenCalled();
  });

  it('never reloads when storage is blocked, as it couldn’t tell a loop', () => {
    const reload = vi.fn();
    const blocked = { getItem: () => { throw new Error('blocked'); }, setItem: () => { throw new Error('blocked'); } };
    expect(reloadForStaleBuild({ storage: blocked, reload, online: true, now: START })).toBe(false);
    expect(reload).not.toHaveBeenCalled();
  });
});

describe('listenForStaleBuild', () => {
  it('reloads on Vite’s preloadError event', () => {
    const target = new EventTarget();
    const reload = vi.fn();
    listenForStaleBuild(target, { storage: memoryStorage(), reload, online: true, now: START });
    target.dispatchEvent(new Event('other'));
    expect(reload).not.toHaveBeenCalled();
    target.dispatchEvent(new Event('vite:preloadError'));
    expect(reload).toHaveBeenCalledTimes(1);
  });
});
