// The daily landmark's result to share once the day is over: the words to paste (never the
// answer), copying them, and the share button.
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import DailyResult from '@/components/daily/DailyResult';
import { DAILY_URL } from '@/utils/daily/dailyWords';

const miss = (code, km, direction) => ({ code, correct: false, km, direction });
const right = (code) => ({ code, correct: true, km: 0, direction: null });

afterEach(() => vi.unstubAllGlobals());

describe('the result to share', () => {
  it('is the number, the score and a square per guess, with the address', () => {
    render(<DailyResult number={12} guesses={[miss('ES', 1050, 'NE'), right('FR')]} won />);
    expect(document.querySelector('[data-daily-share-text]').textContent).toBe(['Daily landmark, 20 Dec 2026: 2/6', '🟧↗️ 🟩', DAILY_URL].join('\n'));
    expect(screen.getByText('Share your result')).toBeTruthy();
  });

  it('gives a lost day’s closest miss, in the viewer’s unit', () => {
    const guesses = ['ES', 'DE', 'IT', 'PT', 'BE', 'CH'].map((code, i) => miss(code, 300 + i * 100, 'N'));
    render(<DailyResult number={3} guesses={guesses} won={false} unit='km' />);
    expect(document.querySelector('[data-daily-share-text]').textContent).toContain('Closest: 300 km away');
  });

  it('copies the result to paste into a chat', async () => {
    const writeText = vi.fn(() => Promise.resolve());
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText } });
    render(<DailyResult number={12} guesses={[right('FR')]} won />);
    fireEvent.click(screen.getByText('Copy the result'));
    expect(await screen.findByText('The result is copied: paste it into a chat.')).toBeTruthy();
    expect(writeText).toHaveBeenCalledWith(['Daily landmark, 20 Dec 2026: 1/6', '🟩', DAILY_URL].join('\n'));
  });

  it('says how to copy it when the browser won’t', async () => {
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText: () => Promise.reject(new Error('no')) } });
    render(<DailyResult number={12} guesses={[right('FR')]} won />);
    fireEvent.click(screen.getByText('Copy the result'));
    expect(await screen.findByText('It couldn’t be copied here: select the result above and copy it.')).toBeTruthy();
  });

  it('keeps the copy’s message line in the page from the start, empty', () => {
    render(<DailyResult number={12} guesses={[right('FR')]} won />);
    const status = document.querySelector('[data-daily-share] [role="status"]');
    expect(status).toBeTruthy();
    expect(status.textContent).toBe('');
  });
});
