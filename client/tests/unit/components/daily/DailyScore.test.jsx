// The daily landmark's score under the guesses once the day is over.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyScore from '@/components/daily/DailyScore';

const miss = (code) => ({ code, correct: false, km: 900, direction: 'N' });
const right = (code) => ({ code, correct: true, km: 0, direction: null });

describe('the score', () => {
  it('is the guesses taken out of six, with a trophy, when won', () => {
    render(<DailyScore guesses={[miss('SE'), miss('NO'), right('FI')]} won />);
    const score = document.querySelector('[data-daily-score]');
    expect(score.getAttribute('data-daily-score')).toBe('won');
    expect(score.textContent).toBe('Your score: 3/6');
    expect(score.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });

  it('is X out of six, without a trophy, when not', () => {
    render(<DailyScore guesses={['SE', 'NO', 'DK', 'EE', 'LV', 'LT'].map(miss)} won={false} />);
    const score = document.querySelector('[data-daily-score]');
    expect(score.getAttribute('data-daily-score')).toBe('lost');
    expect(score.textContent).toBe('Your score: X/6');
    expect(score.querySelector('svg')).toBeNull();
  });
});
