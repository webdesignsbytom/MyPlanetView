// The daily landmark's score under the guesses once the day is over: a rubber stamp.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyScore from '@/components/daily/DailyScore';

const miss = (code) => ({ code, correct: false, km: 900, direction: 'N' });
const right = (code) => ({ code, correct: true, km: 0, direction: null });

const stampOf = (score) => score.querySelector('[data-score-stamp]');
const said = (score) => score.querySelector('.sr-only').textContent;

describe('the score stamp', () => {
  it('is the guesses taken out of six, in gold between laurels, when found', () => {
    render(<DailyScore guesses={[miss('SE'), miss('NO'), right('FI')]} won />);
    const score = document.querySelector('[data-daily-score]');
    expect(score.getAttribute('data-daily-score')).toBe('won');
    const stamp = stampOf(score);
    // A drawing, hidden from screen readers, which hear the score in words
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(said(score)).toBe('Your score: 3/6');
    expect(stamp.getAttribute('class')).toContain('text-atlas-gold');
    expect(stamp.querySelector('mask text').textContent).toBe('TODAY’S SCORE');
    expect(stamp.querySelector('[data-score-figure]').textContent).toBe('3/6');
    expect(stamp.querySelector('[data-score-foot]').textContent).toBe('FOUND IN 3 GUESSES');
    expect([...stamp.querySelectorAll('[data-score-laurel]')].map((branch) => branch.getAttribute('data-score-laurel'))).toEqual(['left', 'right']);
    expect(stamp.querySelector('[data-score-dashes]')).toBeNull();
  });

  it('says a first guess right', () => {
    render(<DailyScore guesses={[right('FI')]} won />);
    const score = document.querySelector('[data-daily-score]');
    expect(said(score)).toBe('Your score: 1/6');
    expect(stampOf(score).querySelector('[data-score-foot]').textContent).toBe('FOUND FIRST TIME');
  });

  it('is X out of six, in the problem colour with no laurels, when not found', () => {
    render(<DailyScore guesses={['SE', 'NO', 'DK', 'EE', 'LV', 'LT'].map(miss)} won={false} />);
    const score = document.querySelector('[data-daily-score]');
    expect(score.getAttribute('data-daily-score')).toBe('lost');
    expect(said(score)).toBe('Your score: X/6');
    const stamp = stampOf(score);
    expect(stamp.getAttribute('class')).toContain('text-atlas-alert');
    expect(stamp.querySelector('[data-score-figure]').textContent).toBe('X/6');
    expect(stamp.querySelector('[data-score-foot]').textContent).toBe('TRY AGAIN TOMORROW');
    expect(stamp.querySelector('[data-score-laurel]')).toBeNull();
    expect(stamp.querySelector('[data-score-dashes]')).not.toBeNull();
  });

  it('cuts the band’s words out with a mask of its own, so two stamps never share one', () => {
    render(
      <>
        <DailyScore guesses={[right('FI')]} won />
        <DailyScore guesses={[right('FI')]} won />
      </>,
    );
    const ids = [...document.querySelectorAll('[data-score-stamp] mask')].map((mask) => mask.id);
    expect(new Set(ids).size).toBe(2);
    for (const stamp of document.querySelectorAll('[data-score-stamp]')) {
      expect(stamp.querySelector('rect[mask]').getAttribute('mask')).toBe(`url(#${stamp.querySelector('mask').id})`);
    }
  });
});
