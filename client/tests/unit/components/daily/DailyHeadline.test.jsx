// The daily landmark's headline once the day is over: got it or not, then what and where.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import DailyHeadline from '@/components/daily/DailyHeadline';

const EIFFEL = { id: 'eiffel-tower', name: 'Eiffel Tower', maps: ['FR'] };
const BIG_BEN = { id: 'big-ben', name: 'Big Ben', maps: ['GB', 'XE'] };
const miss = (code) => ({ code, correct: false, km: 900, direction: 'N' });
const right = (code) => ({ code, correct: true, km: 0, direction: null });

describe('the headline', () => {
  it('says it was found, in how many, and what it was', () => {
    render(<DailyHeadline model={EIFFEL} guesses={[miss('ES'), miss('DE'), right('FR')]} won />);
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe('You got it in 3!');
    expect(document.querySelector('[data-daily-answer]').textContent).toBe('It’s Eiffel Tower, in France.');
  });

  it('says “First time!” for one guess, and a UK nation’s model is the UK’s', () => {
    render(<DailyHeadline model={BIG_BEN} guesses={[right('GB')]} won />);
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe('First time!');
    expect(document.querySelector('[data-daily-answer]').textContent).toBe('It’s Big Ben, in the United Kingdom.');
  });

  it('says it wasn’t found', () => {
    render(<DailyHeadline model={EIFFEL} guesses={['ES', 'DE', 'IT', 'PT', 'BE', 'CH'].map(miss)} won={false} />);
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe('Not this time');
  });
});
