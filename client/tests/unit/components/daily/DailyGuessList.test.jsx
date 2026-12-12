// The daily landmark's guesses so far: a row each, then the tries still to come.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyGuessList from '@/components/daily/DailyGuessList';

describe('the guesses so far', () => {
  it('shows each guess’s square, country, distance and way, and the empty rows left', () => {
    render(
      <DailyGuessList
        guesses={[
          { code: 'ES', correct: false, km: 640, direction: 'NE' },
          { code: 'FR', correct: true, km: 0, direction: null },
        ]}
      />,
    );
    const rows = [...document.querySelectorAll('[data-daily-guess]')];
    expect(rows.map((row) => [row.getAttribute('data-daily-guess'), row.getAttribute('data-correct')])).toEqual([
      ['ES', 'false'],
      ['FR', 'true'],
    ]);
    expect(rows[0].textContent).toContain('🟨');
    expect(rows[0].textContent).toContain('Guess 1: Spain');
    expect(rows[0].textContent).toContain('640 km (398 miles) away');
    expect(rows[0].textContent).toContain('to the north-east');
    expect(rows[1].textContent).toContain('Right!');
    expect(document.querySelectorAll('[data-daily-empty]')).toHaveLength(4);
  });

  it('shows six empty rows before the first guess, and no list', () => {
    render(<DailyGuessList guesses={[]} />);
    expect(document.querySelector('ol')).toBeNull();
    expect(document.querySelectorAll('[data-daily-empty]')).toHaveLength(6);
  });
});
