import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import useEscapeKeyLock from '@/hooks/useEscapeKeyLock';

// 2 Jan 2027, the browser test run's finding 29; the user: "closing the slideshow full screen
// should not exit the apps full screen mode". Chrome's Keyboard Lock as a stand-in.
let full;
let keyboard;
const key = (type, init = {}) =>
  act(() => {
    window.dispatchEvent(new KeyboardEvent(type, { key: 'Escape', ...init }));
  });
const settle = () => act(async () => {});

beforeEach(() => {
  full = null;
  keyboard = { lock: vi.fn(() => Promise.resolve()), unlock: vi.fn() };
  Object.defineProperty(navigator, 'keyboard', { value: keyboard, configurable: true });
  Object.defineProperty(document, 'fullscreenElement', { get: () => full, configurable: true });
});
afterEach(() => {
  vi.useRealTimers();
  delete navigator.keyboard;
  delete document.fullscreenElement;
});

describe('useEscapeKeyLock', () => {
  it('asks for the Escape key only while wanted, and gives it back after', async () => {
    const { rerender, unmount } = renderHook(({ active }) => useEscapeKeyLock(active), { initialProps: { active: false } });
    expect(keyboard.lock).not.toHaveBeenCalled();
    rerender({ active: true });
    expect(keyboard.lock).toHaveBeenCalledWith(['Escape']);
    await settle();
    rerender({ active: false });
    expect(keyboard.unlock).toHaveBeenCalledTimes(1);
    unmount();
    expect(keyboard.unlock).toHaveBeenCalledTimes(1);
  });

  it('keeps a short press from the browser only once locked, and only while the page is full screen', async () => {
    const { result } = renderHook(() => useEscapeKeyLock(true));
    full = document.documentElement;
    expect(result.current.kept()).toBe(false);
    await settle();
    expect(result.current.kept()).toBe(true);
    full = null;
    expect(result.current.kept()).toBe(false);
  });

  it('keeps nothing where the browser refuses the lock or has none', async () => {
    keyboard.lock.mockReturnValue(Promise.reject(new Error('not allowed in a frame')));
    full = document.documentElement;
    const refused = renderHook(() => useEscapeKeyLock(true));
    await settle();
    expect(refused.result.current.kept()).toBe(false);
    refused.unmount();

    delete navigator.keyboard;
    const none = renderHook(() => useEscapeKeyLock(true));
    await settle();
    expect(none.result.current.kept()).toBe(false);
    expect(() => none.unmount()).not.toThrow();
  });

  it('says when a press is the key held down', () => {
    const { result } = renderHook(() => useEscapeKeyLock(true));
    key('keydown');
    expect(result.current.held()).toBe(false);
    key('keydown', { repeat: true });
    expect(result.current.held()).toBe(true);
    key('keyup');
    expect(result.current.held()).toBe(false);
    // Other keys change nothing
    key('keydown', { key: 'a', repeat: true });
    expect(result.current.held()).toBe(false);
  });

  // The press that closed the show mustn't have its release taken as the browser's
  it('gives the key back once the Escape press that ended it is released', async () => {
    const { unmount } = renderHook(() => useEscapeKeyLock(true));
    await settle();
    key('keydown');
    unmount();
    expect(keyboard.unlock).not.toHaveBeenCalled();
    key('keyup', { key: 'a' });
    expect(keyboard.unlock).not.toHaveBeenCalled();
    key('keyup');
    expect(keyboard.unlock).toHaveBeenCalledTimes(1);
  });

  it('gives it back after a while if that release never comes', async () => {
    vi.useFakeTimers();
    const { unmount } = renderHook(() => useEscapeKeyLock(true));
    key('keydown');
    unmount();
    expect(keyboard.unlock).not.toHaveBeenCalled();
    act(() => {
      vi.advanceTimersByTime(1500);
    });
    expect(keyboard.unlock).toHaveBeenCalledTimes(1);
  });

  it('keeps the key while another still wants it (a show closed and another opened straight after)', () => {
    const first = renderHook(() => useEscapeKeyLock(true));
    const second = renderHook(() => useEscapeKeyLock(true));
    first.unmount();
    expect(keyboard.unlock).not.toHaveBeenCalled();
    second.unmount();
    expect(keyboard.unlock).toHaveBeenCalledTimes(1);
  });
});
