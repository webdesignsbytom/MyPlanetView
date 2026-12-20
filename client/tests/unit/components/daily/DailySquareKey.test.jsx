// The game history's key to its squares, its totals, and a guess's drawn square (20 Dec 2026,
// the user's wish: "what my total score is. And what these squares mean").
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import DailyGuessSquare from '@/components/daily/DailyGuessSquare';
import DailyHistoryTotals from '@/components/daily/DailyHistoryTotals';
import DailySquareKey from '@/components/daily/DailySquareKey';

describe('a guess’s square', () => {
  it('is coloured by its kind, an arrow the way to the landmark, a tick when right', () => {
    const { container, rerender } = render(<DailyGuessSquare kind='near' direction='SW' />);
    const square = container.querySelector('[data-daily-square]');
    expect(square.getAttribute('data-daily-square')).toBe('near');
    expect(square.className).toContain('daily-square-near');
    expect(square.getAttribute('aria-hidden')).toBe('true');
    expect(square.querySelector('[data-daily-square-way]').getAttribute('class')).toContain('rotate-225');
    rerender(<DailyGuessSquare kind='right' />);
    expect(container.querySelector('[data-daily-square-way]')).toBeNull();
    expect(container.querySelector('[data-daily-square="right"] svg')).toBeTruthy();
  });
});

describe('the squares’ key', () => {
  it('says what each colour and the arrow mean, in the viewer’s unit', () => {
    render(<DailySquareKey unit='miles' />);
    expect(screen.getByRole('heading', { level: 3, name: 'What the squares mean' })).toBeTruthy();
    const kinds = [...document.querySelectorAll('[data-daily-key-kind]')];
    expect(kinds.map((li) => [li.getAttribute('data-daily-key-kind'), li.textContent])).toEqual([
      ['right', 'Right country'],
      ['close', 'Under 621 miles away'],
      ['near', 'Under 1,864 miles away'],
      ['far', '1,864 miles or more away'],
    ]);
    expect(kinds.map((li) => li.querySelector('[data-daily-square]').getAttribute('data-daily-square'))).toEqual(['right', 'close', 'near', 'far']);
    expect(document.querySelector('[data-daily-key-arrow]').textContent).toBe('The arrow points the way from the country you guessed to the landmark.');
  });
});

describe('the history’s totals', () => {
  const figures = () => [...document.querySelectorAll('[data-daily-history-total]')].map((field) => [field.querySelector('dt').textContent, field.querySelector('dd').textContent]);

  it('counts the games, won and lost', () => {
    render(<DailyHistoryTotals totals={{ games: 3, won: 1, lost: 2, unfinished: 0 }} />);
    expect(document.querySelector('[data-daily-history-totals]').getAttribute('aria-label')).toBe('Your totals');
    expect(figures()).toEqual([
      ['Games', '3'],
      ['Won', '1'],
      ['Lost', '2'],
    ]);
  });

  it('and those left unfinished, only when there are some', () => {
    render(<DailyHistoryTotals totals={{ games: 4, won: 1, lost: 2, unfinished: 1 }} />);
    expect(figures().map(([label]) => label)).toEqual(['Games', 'Won', 'Lost', 'Unfinished']);
  });
});
