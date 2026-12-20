// The daily landmark's hooks: today's number (null in the first render, a new one at UTC
// midnight) and the plays kept in this browser.
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import useDailyNumber, { useTimeToNextDaily } from '@/hooks/useDailyNumber';
import useDailyPlays, { DAILY_STORAGE_KEY, forgetDailyPlays, recordDailyGuess } from '@/hooks/useDailyPlays';

const right = (code) => ({ code, correct: true, km: 0, direction: null });
const miss = (code) => ({ code, correct: false, km: 900, direction: 'N' });

describe('today’s number', () => {
  afterEach(() => vi.useRealTimers());

  it('is null in the first render, as the build saves it', () => {
    function Show() {
      return <span>{String(useDailyNumber())}</span>;
    }
    expect(renderToString(<Show />)).toContain('null');
  });

  it('is the day’s by the UTC date, and moves on at midnight', () => {
    vi.useFakeTimers({ now: new Date('2026-12-10T23:59:00Z') });
    const { result } = renderHook(() => useDailyNumber());
    expect(result.current).toBe(2);
    act(() => vi.advanceTimersByTime(61 * 1000));
    expect(result.current).toBe(3);
  });

  it('counts down to the next one each second', () => {
    vi.useFakeTimers({ now: new Date('2026-12-10T23:00:00Z') });
    const { result } = renderHook(() => useTimeToNextDaily());
    expect(result.current).toBe(3600 * 1000);
    act(() => vi.advanceTimersByTime(1000));
    expect(result.current).toBe(3599 * 1000);
  });
});

describe('the plays kept here', () => {
  beforeEach(() => forgetDailyPlays());

  it('reads what this browser kept', () => {
    localStorage.setItem(DAILY_STORAGE_KEY, JSON.stringify({ days: { 4: { guesses: [right('FR')], result: 'won' } } }));
    const { result } = renderHook(() => useDailyPlays());
    expect(result.current).toEqual({ 4: { guesses: [right('FR')], result: 'won' } });
  });

  it('keeps each guess, and finishes the day when one is right', () => {
    const { result } = renderHook(() => useDailyPlays());
    expect(result.current).toEqual({});
    const before = Date.now();
    act(() => recordDailyGuess(5, miss('ES')));
    // With when it was made, for the game history's "Played"
    expect(result.current[5]).toMatchObject({ guesses: [miss('ES')], result: null });
    expect(result.current[5].playedAt).toBeGreaterThanOrEqual(before);
    expect(JSON.parse(localStorage.getItem(DAILY_STORAGE_KEY)).days[5].playedAt).toBe(result.current[5].playedAt);
    act(() => recordDailyGuess(5, right('FR')));
    expect(result.current[5].result).toBe('won');
    expect(JSON.parse(localStorage.getItem(DAILY_STORAGE_KEY)).days[5].guesses).toHaveLength(2);
  });

  it('shows a play made in another tab', () => {
    const { result } = renderHook(() => useDailyPlays());
    const text = JSON.stringify({ days: { 7: { guesses: [right('IT')], result: 'won' } } });
    act(() => {
      window.dispatchEvent(new StorageEvent('storage', { key: DAILY_STORAGE_KEY, newValue: text }));
    });
    expect(result.current[7].result).toBe('won');
  });

  it('is empty in the first render', () => {
    localStorage.setItem(DAILY_STORAGE_KEY, JSON.stringify({ days: { 4: { guesses: [right('FR')], result: 'won' } } }));
    function Show() {
      return <span>{JSON.stringify(useDailyPlays())}</span>;
    }
    expect(renderToString(<Show />)).toContain('{}');
  });
});
