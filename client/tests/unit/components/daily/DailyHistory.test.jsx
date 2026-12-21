// The daily landmark's game history card: the note for no games, waiting for the models, the
// games newest first and "Show all".
import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import DailyHistory from '@/components/daily/DailyHistory';
import { dailyModelId } from '@/utils/daily/dailyRules';

const right = (code) => ({ code, correct: true, km: 0, direction: null });
const won = { guesses: [right('FI')], result: 'won' };
const playsFor = (count) => Object.fromEntries(Array.from({ length: count }, (_, i) => [i + 1, won]));
const MODELS = Array.from({ length: 12 }, (_, i) => ({
  id: dailyModelId(i + 1),
  name: `Landmark ${i + 1}`,
  maps: ['FI'],
  aspect: 1,
  images: { 160: `/m${i + 1}.webp` },
}));
const items = () => [...document.querySelectorAll('[data-daily-history-item]')].map((li) => li.getAttribute('data-daily-history-item'));

describe('the game history', () => {
  it('says what it will list before any game, and in the first render', () => {
    render(<DailyHistory plays={{}} today={null} models={null} />);
    expect(screen.getByRole('heading', { level: 2, name: 'Your game history' })).toBeTruthy();
    expect(document.querySelector('[data-daily-history-empty]')).toBeTruthy();
  });

  it('waits for the landmarks’ names, then lists the games newest first', () => {
    const { rerender } = render(<DailyHistory plays={playsFor(3)} today={4} models={null} />);
    // The photo album's loading page (19 Dec 2026, the user's wish), as today's landmark
    const loading = document.querySelector('[data-daily-history-loading] [data-panel-busy]');
    expect(loading.getAttribute('role')).toBe('status');
    expect(loading.querySelector('p').textContent).toBe('Opening your past landmarks…');
    expect(loading.querySelector('[data-busy-ring]')).toBeTruthy();
    rerender(<DailyHistory plays={playsFor(3)} today={4} models={MODELS} />);
    expect(items()).toEqual(['3', '2', '1']);
    // No line counting them (21 Dec 2026, the user's wish): the totals' stamp says how many
    expect(document.querySelector('[data-daily-history-count]')).toBeNull();
    expect(document.body.textContent).not.toContain('newest first');
    expect(screen.getByRole('list', { name: 'Your games' })).toBeTruthy();
    expect(screen.queryByText(/^Show all/)).toBeNull();
  });

  // 20 Dec 2026, the user's wish: "what my total score is. And what these squares mean"
  it('gives the totals and the squares’ key before the games, in the viewer’s unit', () => {
    const lost = { guesses: Array.from({ length: 6 }, () => ({ code: 'SE', correct: false, km: 400, direction: 'E' })), result: 'lost' };
    render(<DailyHistory plays={{ ...playsFor(2), 3: lost }} today={4} models={MODELS} unit='miles' />);
    const totals = document.querySelector('[data-daily-history-totals]');
    expect([...totals.querySelectorAll('dd')].map((dd) => dd.textContent)).toEqual(['3', '2', '1']);
    const key = document.querySelector('[data-daily-history-key]');
    expect(key.textContent).toContain('Under 621 miles away');
    const games = document.querySelector('#daily-history-games');
    expect(totals.compareDocumentPosition(key) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(key.compareDocumentPosition(games) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(document.querySelector('[data-daily-history-item="3"] [data-daily-history-marks] li .sr-only').textContent).toBe(
      'Guess 1, Sweden: 249 miles away, to the east.'
    );
  });

  it('lists the numbers alone when the landmarks couldn’t load', () => {
    render(<DailyHistory plays={playsFor(1)} today={2} models={null} failed />);
    expect(document.querySelector('[data-daily-history-place]').textContent).toBe('That day’s landmark');
  });

  it('shows a week, then every game with “Show all”, and fewer again', () => {
    render(<DailyHistory plays={playsFor(10)} today={11} models={MODELS} />);
    expect(items()).toEqual(['10', '9', '8', '7', '6', '5', '4']);
    const more = screen.getByText('Show all 10 games');
    expect(more.getAttribute('aria-expanded')).toBe('false');
    expect(more.getAttribute('aria-controls')).toBe('daily-history-games');
    fireEvent.click(more);
    expect(items()).toHaveLength(10);
    fireEvent.click(screen.getByText('Show fewer'));
    expect(items()).toHaveLength(7);
  });
});
