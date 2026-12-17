// The daily landmark's guesses so far: a slim row each, the distance in the viewer's unit alone.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyGuessList from '@/components/daily/DailyGuessList';

const GUESSES = [
  { code: 'BA', correct: false, km: 1197, direction: 'W' },
  { code: 'ES', correct: false, km: 640, direction: 'NE' },
  { code: 'FR', correct: true, km: 0, direction: null },
];

describe('the guesses so far', () => {
  it('shows each guess’s whole country, its distance in km and the way', () => {
    render(<DailyGuessList guesses={GUESSES} />);
    const rows = [...document.querySelectorAll('[data-daily-guess]')];
    expect(rows.map((row) => [row.getAttribute('data-daily-guess'), row.getAttribute('data-correct')])).toEqual([
      ['BA', 'false'],
      ['ES', 'false'],
      ['FR', 'true'],
    ]);
    expect(rows[0].textContent).toContain('Guess 1: Bosnia and Herzegovina');
    // Never cut short
    expect(rows[0].querySelector('.truncate')).toBeNull();
    expect(rows[0].querySelector('[data-daily-distance]').textContent).toBe('1,197 km away, to the west');
    expect(rows[1].querySelector('[data-daily-distance]').textContent).toBe('640 km away, to the north-east');
    expect(rows[2].textContent).toContain('Right!');
    expect(rows[2].querySelector('[data-daily-distance]')).toBeNull();
  });

  it('says it in miles alone when that’s the viewer’s unit', () => {
    render(<DailyGuessList guesses={GUESSES} unit='miles' />);
    const distances = [...document.querySelectorAll('[data-daily-distance]')].map((el) => el.textContent);
    expect(distances).toEqual(['744 miles away, to the west', '398 miles away, to the north-east']);
    expect(distances.join(' ')).not.toContain('km');
  });

  it('draws each way as one arrow turned, with no squares or emoji', () => {
    render(<DailyGuessList guesses={GUESSES} />);
    const arrows = [...document.querySelectorAll('[data-daily-way]')];
    expect(arrows.map((arrow) => [arrow.getAttribute('data-daily-way'), arrow.getAttribute('class').match(/rotate-\d+/)[0]])).toEqual([
      ['W', 'rotate-270'],
      ['NE', 'rotate-45'],
    ]);
    expect(arrows.every((arrow) => arrow.getAttribute('aria-hidden') === 'true')).toBe(true);
    expect(document.body.textContent).not.toMatch(/🟩|🟨|🟧|🟥|⬅️|↗️/u);
  });

  it('draws nothing before the first guess: no empty rows', () => {
    const { container } = render(<DailyGuessList guesses={[]} />);
    expect(container.innerHTML).toBe('');
  });
});
