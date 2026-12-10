// When the "Make your own map" card is due (src/hooks/useSignUpInvite.js; docs/API.md "Where
// sign-ups come from"): three countries opened, a minute on the page, or a slideshow's end;
// once a visit; never for anyone it isn't for.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import useSignUpInvite from '@/hooks/useSignUpInvite';

beforeEach(() => {
  sessionStorage.clear();
  vi.useFakeTimers();
});
afterEach(() => vi.useRealTimers());

const hook = (props = { enabled: true, ready: true }) => renderHook((p) => useSignUpInvite(p), { initialProps: props });

describe('useSignUpInvite', () => {
  it('is due after three different countries are opened', () => {
    const { result } = hook();
    act(() => {
      result.current.countryOpened('FR');
      result.current.countryOpened('FR');
      result.current.countryOpened('IT');
    });
    expect(result.current.due).toBe(false);
    act(() => result.current.countryOpened('ES'));
    expect(result.current.due).toBe(true);
  });

  it('is due a minute after the page is drawn, not before', () => {
    const { result, rerender } = hook({ enabled: true, ready: false });
    act(() => vi.advanceTimersByTime(120_000));
    expect(result.current.due).toBe(false);
    rerender({ enabled: true, ready: true });
    act(() => vi.advanceTimersByTime(59_000));
    expect(result.current.due).toBe(false);
    act(() => vi.advanceTimersByTime(1_000));
    expect(result.current.due).toBe(true);
  });

  it('is due when a slideshow ends', () => {
    const { result } = hook();
    act(() => result.current.slideshowEnded());
    expect(result.current.due).toBe(true);
  });

  it('“Not now” puts it away for the visit', () => {
    const { result, unmount } = hook();
    act(() => result.current.slideshowEnded());
    act(() => result.current.close());
    expect(result.current.due).toBe(false);
    expect(sessionStorage.getItem('mpv:signUpInvite')).toBe('1');
    unmount();
    // A page opened later in the visit never asks again
    const again = hook();
    act(() => again.result.current.slideshowEnded());
    expect(again.result.current.due).toBe(false);
  });

  it('is never due for anyone it isn’t for', () => {
    const { result } = hook({ enabled: false, ready: true });
    act(() => {
      result.current.slideshowEnded();
      ['FR', 'IT', 'ES', 'PT'].forEach(result.current.countryOpened);
      vi.advanceTimersByTime(120_000);
    });
    expect(result.current.due).toBe(false);
  });
});
