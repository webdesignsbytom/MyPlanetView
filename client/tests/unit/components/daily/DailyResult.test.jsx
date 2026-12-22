// The daily landmark's result to share once the day is over: the words to paste (never the
// answer), copying them with the copy icon inside their box, and the share button.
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

  // 21 Dec 2026, the user's wish: "this should have a copy icon inside the input" (a "Copy the
  // result" button under it before)
  it('has the copy icon inside the result’s box, at its top right, and no copy button under it', () => {
    render(<DailyResult number={12} guesses={[right('FR')]} won />);
    const copy = document.querySelector('[data-daily-copy]');
    expect(copy.getAttribute('aria-label')).toBe('Copy the result');
    expect(copy.className).toContain('absolute');
    expect(copy.className).toContain('top-1');
    expect(copy.parentElement.querySelector('[data-daily-share-text]').className).toContain('pr-12');
    expect(screen.queryByText('Copy the result')).toBeNull();
    expect(copy.getAttribute('data-copied')).toBe('false');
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
    const copy = document.querySelector('[data-daily-copy]');
    fireEvent.click(copy);
    expect(await screen.findByText('The result is copied: paste it into a chat.')).toBeTruthy();
    expect(writeText).toHaveBeenCalledWith(['Daily landmark, 20 Dec 2026: 1/6', '🟩', DAILY_URL].join('\n'));
    // Its tick for a moment
    expect(copy.getAttribute('data-copied')).toBe('true');
  });

  it('says how to copy it when the browser won’t', async () => {
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText: () => Promise.reject(new Error('no')) } });
    render(<DailyResult number={12} guesses={[right('FR')]} won />);
    fireEvent.click(document.querySelector('[data-daily-copy]'));
    expect(await screen.findByText('It couldn’t be copied here: select the result above and copy it.')).toBeTruthy();
    expect(document.querySelector('[data-daily-copy]').getAttribute('data-copied')).toBe('false');
  });

  it('keeps the copy’s message line in the page from the start, empty', () => {
    render(<DailyResult number={12} guesses={[right('FR')]} won />);
    const status = document.querySelector('[data-daily-share] [role="status"]');
    expect(status).toBeTruthy();
    expect(status.textContent).toBe('');
  });
});
