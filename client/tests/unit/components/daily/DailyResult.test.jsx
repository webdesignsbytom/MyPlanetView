// The daily landmark's game over: the answer, the result to paste, copying it, the record and the
// time to the next one.
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import DailyResult from '@/components/daily/DailyResult';
import { DAILY_URL } from '@/utils/daily/dailyWords';

const EIFFEL = { id: 'eiffel-tower', name: 'Eiffel Tower', latitude: 48.8583, longitude: 2.29448, maps: ['FR'] };
const BIG_BEN = { id: 'big-ben', name: 'Big Ben', latitude: 51.50073, longitude: -0.12462, maps: ['GB', 'XE'] };
const STATS = { played: 4, won: 3, streak: 2, best: 3 };
const miss = (code, km, direction) => ({ code, correct: false, km, direction });
const right = (code) => ({ code, correct: true, km: 0, direction: null });

afterEach(() => vi.unstubAllGlobals());

describe('the result', () => {
  it('says it was found, in how many, and what it was', () => {
    render(<DailyResult number={12} model={EIFFEL} guesses={[miss('ES', 1050, 'NE'), right('FR')]} won stats={STATS} />);
    expect(document.querySelector('[data-daily-result]').getAttribute('data-daily-result')).toBe('won');
    expect(screen.getByText('You got it in 2!')).toBeTruthy();
    expect(document.querySelector('[data-daily-answer]').textContent).toBe('It’s Eiffel Tower, in France.');
    expect(document.querySelector('[data-daily-share-text]').textContent).toBe(['Daily landmark #12: 2/6', '🟧↗️ 🟩', DAILY_URL].join('\n'));
  });

  it('says “First time!” for one guess, and a UK nation’s model is the UK’s', () => {
    render(<DailyResult number={1} model={BIG_BEN} guesses={[right('GB')]} won stats={STATS} />);
    expect(screen.getByText('First time!')).toBeTruthy();
    expect(document.querySelector('[data-daily-answer]').textContent).toBe('It’s Big Ben, in the United Kingdom.');
  });

  it('says it wasn’t found, with the closest miss in the result', () => {
    const guesses = ['ES', 'DE', 'IT', 'PT', 'BE', 'CH'].map((code, i) => miss(code, 300 + i * 100, 'N'));
    render(<DailyResult number={3} model={EIFFEL} guesses={guesses} won={false} stats={STATS} />);
    expect(document.querySelector('[data-daily-result]').getAttribute('data-daily-result')).toBe('lost');
    expect(screen.getByText('Not this time')).toBeTruthy();
    expect(document.querySelector('[data-daily-share-text]').textContent).toContain('Closest: 300 km (186 miles) away');
  });

  it('copies the result to paste into a chat', async () => {
    const writeText = vi.fn(() => Promise.resolve());
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText } });
    render(<DailyResult number={12} model={EIFFEL} guesses={[right('FR')]} won stats={STATS} />);
    fireEvent.click(screen.getByText('Copy the result'));
    expect(await screen.findByText('The result is copied: paste it into a chat.')).toBeTruthy();
    expect(writeText).toHaveBeenCalledWith(['Daily landmark #12: 1/6', '🟩', DAILY_URL].join('\n'));
  });

  it('says how to copy it when the browser won’t', async () => {
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText: () => Promise.reject(new Error('no')) } });
    render(<DailyResult number={12} model={EIFFEL} guesses={[right('FR')]} won stats={STATS} />);
    fireEvent.click(screen.getByText('Copy the result'));
    expect(await screen.findByText('It couldn’t be copied here: select the result above and copy it.')).toBeTruthy();
  });

  it('shows this browser’s record, a way to share and the time to the next one', () => {
    render(<DailyResult number={12} model={EIFFEL} guesses={[right('FR')]} won stats={STATS} />);
    const stats = document.querySelector('[data-daily-stats]');
    expect([...stats.querySelectorAll('dd')].map((dd) => dd.textContent)).toEqual(['4', '3', '2', '3']);
    expect(stats.textContent).toContain('Best streak');
    expect(screen.getByText('Share your result')).toBeTruthy();
    expect(document.querySelector('[data-daily-countdown]').textContent).toMatch(/^Next landmark in \d\d:\d\d:\d\d/);
  });
});
