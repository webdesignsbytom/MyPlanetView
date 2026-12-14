// Once someone is signed in, their challenges and bucket list are fetched in the background
// (14 Dec 2026, the user's wish): src/hooks/useSignedInPreloads.js
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook } from '@testing-library/react';
import useSignedInPreloads from '@/hooks/useSignedInPreloads';
import { useAuth } from '@/auth/AuthContext';
import { preloadSignedIn } from '@/utils/data/signedInPreloads';

vi.mock('@/auth/AuthContext', () => ({ useAuth: vi.fn() }));
vi.mock('@/utils/data/signedInPreloads', () => ({ preloadSignedIn: vi.fn(() => Promise.resolve()) }));

const signedInAs = (id) => useAuth.mockReturnValue({ user: id ? { id } : null });
// The browser idle (no requestIdleCallback in jsdom: a timer), then the work's code loaded
const idle = async () => {
  await vi.advanceTimersByTimeAsync(10);
  await vi.dynamicImportSettled();
};

beforeEach(() => {
  vi.clearAllMocks();
  vi.useFakeTimers();
});

afterEach(() => {
  vi.useRealTimers();
});

describe('useSignedInPreloads', () => {
  it('fetches in the background once the browser is idle, for whoever is signed in', async () => {
    signedInAs('u1');
    renderHook(() => useSignedInPreloads());
    expect(preloadSignedIn).not.toHaveBeenCalled();
    await idle();
    expect(preloadSignedIn).toHaveBeenCalledTimes(1);
    const [userId, stillWanted] = preloadSignedIn.mock.calls[0];
    expect(userId).toBe('u1');
    expect(stillWanted()).toBe(true);
  });

  it('fetches nothing signed out, or when off (a map framed on another site)', async () => {
    signedInAs(null);
    renderHook(() => useSignedInPreloads());
    signedInAs('u1');
    renderHook(() => useSignedInPreloads(false));
    await idle();
    expect(preloadSignedIn).not.toHaveBeenCalled();
  });

  it('again for another account; signing out before the browser is idle fetches nothing', async () => {
    signedInAs('u1');
    const hook = renderHook(() => useSignedInPreloads());
    await idle();
    const stillWanted = preloadSignedIn.mock.calls[0][1];
    signedInAs('u2');
    hook.rerender();
    // The first account's work is no longer wanted
    expect(stillWanted()).toBe(false);
    await idle();
    expect(preloadSignedIn.mock.calls.map(([id]) => id)).toEqual(['u1', 'u2']);
    signedInAs('u3');
    hook.rerender();
    signedInAs(null);
    hook.rerender();
    await idle();
    expect(preloadSignedIn).toHaveBeenCalledTimes(2);
  });

  it('nothing after the page has gone', async () => {
    signedInAs('u1');
    const hook = renderHook(() => useSignedInPreloads());
    hook.unmount();
    await idle();
    expect(preloadSignedIn).not.toHaveBeenCalled();
  });
});
