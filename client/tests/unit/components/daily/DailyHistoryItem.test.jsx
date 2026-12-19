// One past game in the daily landmark's history.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyHistoryItem from '@/components/daily/DailyHistoryItem';

const MODEL = { id: 'verla', name: 'Verla Mill', maps: ['FI'], aspect: 1.5, images: { 160: '/v-160.webp', 320: '/v-320.webp' } };
const miss = (code, direction) => ({ code, correct: false, km: 400, direction });
const right = (code) => ({ code, correct: true, km: 0, direction: null });
const entry = (over) => ({ number: 1, day: '2026-12-09', modelId: 'verla', guesses: [miss('SE', 'E'), right('FI')], done: true, won: true, ...over });
const item = () => document.querySelector('[data-daily-history-item]');

describe('a past game', () => {
  it('shows the landmark, its day (never a number), its country’s flag, the squares and the score', () => {
    render(<DailyHistoryItem entry={entry()} model={MODEL} />);
    expect(item().getAttribute('data-daily-history-item')).toBe('1');
    expect(item().getAttribute('data-result')).toBe('won');
    expect(item().querySelector('img').getAttribute('src')).toBe('/v-160.webp');
    expect(item().querySelector('img').getAttribute('alt')).toBe('');
    expect(item().querySelector('[data-daily-history-day]').textContent).toBe('Wed 9 Dec 2026');
    expect(item().querySelector('[data-daily-history-place]').textContent).toBe('Verla Mill, Finland');
    const flag = item().querySelector('[data-daily-history-place] img');
    expect([flag.getAttribute('src'), flag.getAttribute('alt')]).toEqual(['/flags/fi.svg', '']);
    expect(item().querySelector('[data-daily-history-marks]').textContent).toBe('🟨➡️ 🟩');
    const result = item().querySelector('[data-daily-history-result]');
    expect(result.getAttribute('data-daily-history-result')).toBe('won');
    expect(result.textContent).toBe('2/6Found in 2 of 6 guesses');
    expect(result.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });

  it('says a game lost, and one left unfinished', () => {
    const { unmount } = render(<DailyHistoryItem entry={entry({ guesses: Array(6).fill(miss('SE', 'E')), won: false })} model={MODEL} />);
    expect(item().querySelector('[data-daily-history-result]').textContent).toBe('X/6Not found');
    unmount();
    render(<DailyHistoryItem entry={entry({ guesses: [miss('SE', 'E')], done: false, won: false })} model={MODEL} />);
    expect(item().getAttribute('data-result')).toBe('unfinished');
    expect(item().querySelector('[data-daily-history-result]').textContent).toBe('UnfinishedNot finished');
  });

  it('says “That day’s landmark” when the landmark isn’t known', () => {
    render(<DailyHistoryItem entry={entry()} model={null} />);
    expect(item().querySelector('[data-daily-history-place]').textContent).toBe('That day’s landmark');
    expect(item().querySelector('img')).toBeNull();
  });
});
