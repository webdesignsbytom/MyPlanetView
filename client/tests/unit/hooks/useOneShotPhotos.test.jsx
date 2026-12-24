// Life's One Shots' photo credits (hooks/useOneShotPhotos.js): their own chunk, fetched the first
// time they're wanted and kept for the visit; until then the items show without photos, and a
// chunk that couldn't be fetched isn't "loading" (audit 3, 23 Dec 2026: every other test replaced
// the hook). The chunk is a small stand-in here; each test loads the hook afresh, cache empty.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, renderHook } from '@testing-library/react';

// The stand-in chunk, registered afresh for each test (vi.mock's would be built once and kept)
const CHUNK = '@/utils/oneShots/oneShotPhotos';
const chunk = { fail: false, loads: 0 };
const standInChunk = () =>
  vi.doMock(CHUNK, () => {
    chunk.loads += 1;
    if (chunk.fail) throw new Error('chunk failed to load');
    return { ONE_SHOT_PHOTOS: { lion: { file: 'lion.jpg' } }, ONE_SHOT_LICENCES: [] };
  });

let hooks;
beforeEach(async () => {
  vi.resetModules();
  chunk.fail = false;
  chunk.loads = 0;
  standInChunk();
  hooks = await import('@/hooks/useOneShotPhotos');
});
afterEach(() => {
  cleanup();
  vi.doUnmock(CHUNK);
});

describe('the credits', () => {
  it('are null until the chunk arrives, then the chunk', async () => {
    const { result } = renderHook(() => hooks.default());
    expect(result.current).toBeNull();
    await vi.waitFor(() => expect(result.current?.ONE_SHOT_PHOTOS).toEqual({ lion: { file: 'lion.jpg' } }));
  });

  it('are fetched once, and kept for the next to ask', async () => {
    await hooks.preloadOneShotPhotos();
    await hooks.preloadOneShotPhotos();
    expect(chunk.loads).toBe(1);
    // Kept: the next hook has them from its first render
    const { result } = renderHook(() => hooks.default());
    expect(result.current?.ONE_SHOT_PHOTOS.lion).toEqual({ file: 'lion.jpg' });
  });

  it('are never asked for while turned off', async () => {
    const { result } = renderHook(() => hooks.default({ enabled: false }));
    expect(result.current).toBeNull();
    await Promise.resolve();
    expect(chunk.loads).toBe(0);
  });
});

describe('the credits with whether they’re still on their way', () => {
  it('are loading until the chunk arrives', async () => {
    const { result } = renderHook(() => hooks.useOneShotPhotoState());
    expect(result.current).toEqual({ photos: null, loading: true });
    await vi.waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.photos.ONE_SHOT_PHOTOS.lion).toEqual({ file: 'lion.jpg' });
  });

  it('stop loading when the chunk can’t be fetched, the items showing without photos', async () => {
    chunk.fail = true;
    const { result } = renderHook(() => hooks.useOneShotPhotoState());
    expect(result.current.loading).toBe(true);
    await vi.waitFor(() => expect(result.current).toEqual({ photos: null, loading: false }));
  });

  it('aren’t loading while turned off', () => {
    const { result } = renderHook(() => hooks.useOneShotPhotoState({ enabled: false }));
    expect(result.current).toEqual({ photos: null, loading: false });
  });
});

describe('a failed fetch', () => {
  it('is tried again the next time the credits are wanted', async () => {
    chunk.fail = true;
    await expect(hooks.preloadOneShotPhotos()).rejects.toThrow();
    chunk.fail = false;
    vi.resetModules();
    standInChunk();
    await expect(hooks.preloadOneShotPhotos()).resolves.toMatchObject({ ONE_SHOT_PHOTOS: { lion: { file: 'lion.jpg' } } });
  });
});
