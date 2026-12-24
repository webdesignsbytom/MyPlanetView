// Where a visit started (hooks/useRememberVisitSource.js): noted once, from the page the site
// first opened on, after the first render (audit 3, 23 Dec 2026: every other test replaced it).
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, renderHook } from '@testing-library/react';

vi.mock('@/utils/account/visitSource', () => ({ rememberVisitSource: vi.fn() }));

const { rememberVisitSource } = await import('@/utils/account/visitSource');
const { default: useRememberVisitSource } = await import('@/hooks/useRememberVisitSource');

afterEach(() => {
  cleanup();
  vi.mocked(rememberVisitSource).mockClear();
  window.history.replaceState(null, '', '/');
});

describe('remembering where the visit started', () => {
  it('passes on the first page’s path, query, referrer and origin', () => {
    window.history.replaceState(null, '', '/pricing?utm_source=newsletter&ref=ABCD');
    const referrer = vi.spyOn(document, 'referrer', 'get').mockReturnValue('https://search.example/');
    renderHook(() => useRememberVisitSource());
    expect(rememberVisitSource).toHaveBeenCalledTimes(1);
    expect(rememberVisitSource).toHaveBeenCalledWith({
      pathname: '/pricing',
      search: '?utm_source=newsletter&ref=ABCD',
      referrer: 'https://search.example/',
      origin: window.location.origin,
    });
    referrer.mockRestore();
  });

  it('notes it once, however often the app draws again or the page changes', () => {
    const { rerender } = renderHook(() => useRememberVisitSource());
    window.history.replaceState(null, '', '/map');
    rerender();
    rerender();
    expect(rememberVisitSource).toHaveBeenCalledTimes(1);
    expect(vi.mocked(rememberVisitSource).mock.calls[0][0].pathname).toBe('/');
  });
});
