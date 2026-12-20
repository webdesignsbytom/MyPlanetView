// One past game in the daily landmark's history, a slim ticket (20 Dec 2026, the user's wish:
// clear whether it was won or lost, when it was played, its score and what its squares mean).
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyHistoryItem from '@/components/daily/DailyHistoryItem';

const MODEL = { id: 'verla', name: 'Verla Mill', maps: ['FI'], aspect: 1.5, images: { 160: '/v-160.webp', 320: '/v-320.webp' } };
const miss = (code, direction, km = 400) => ({ code, correct: false, km, direction });
const right = (code) => ({ code, correct: true, km: 0, direction: null });
const entry = (over) => ({ number: 1, day: '2026-12-09', modelId: 'verla', guesses: [miss('SE', 'E'), right('FI')], done: true, won: true, playedAt: null, ...over });
const item = () => document.querySelector('[data-daily-history-item]');
const squares = () => [...item().querySelectorAll('[data-daily-history-marks] [data-daily-square]')].map((square) => square.getAttribute('data-daily-square'));

describe('a past game', () => {
  it('is a ticket: the landmark on its stub, when it was played, its stamp, the place and its flag', () => {
    render(<DailyHistoryItem entry={entry()} model={MODEL} />);
    expect(item().getAttribute('data-daily-history-item')).toBe('1');
    expect(item().getAttribute('data-result')).toBe('won');
    expect(item().className).toContain('stub-ticket');
    // A won game's ticket has the brighter gold edge
    expect(item().className).toContain('stub-ticket-you');
    const picture = item().querySelector('[data-daily-history-stub] img');
    expect([picture.getAttribute('src'), picture.getAttribute('alt')]).toEqual(['/v-160.webp', '']);
    expect(item().querySelector('[data-daily-history-day]').textContent).toBe('Played Wed 9 Dec 2026');
    expect(item().querySelector('[data-daily-history-place]').textContent).toBe('Verla Mill, Finland');
    const flag = item().querySelector('[data-daily-history-place] img');
    expect([flag.getAttribute('src'), flag.getAttribute('alt')]).toEqual(['/flags/fi.svg', '']);
  });

  it('says it was won on a stamp, with the score in words for screen readers', () => {
    render(<DailyHistoryItem entry={entry()} model={MODEL} />);
    const result = item().querySelector('[data-daily-history-result]');
    expect(result.getAttribute('data-daily-history-result')).toBe('won');
    expect(result.querySelector('[data-daily-history-stamp]').textContent).toBe('Won');
    expect(result.querySelector('[data-daily-history-stamp]').getAttribute('aria-hidden')).toBe('true');
    expect(result.querySelector('.sr-only').textContent).toBe('Won in 2 of 6 guesses');
    expect(item().querySelector('[data-daily-history-guesses]').textContent).toBe('2 of 6');
  });

  it('draws a square per guess with its arrow, each guess in words', () => {
    render(<DailyHistoryItem entry={entry({ guesses: [miss('ES', 'NE', 2500), miss('SE', 'E'), right('FI')] })} model={MODEL} />);
    expect(squares()).toEqual(['near', 'close', 'right']);
    const marks = item().querySelector('[data-daily-history-marks]');
    expect(marks.getAttribute('aria-label')).toBe('Guesses, in order');
    expect(marks.querySelector('[data-daily-square-way]').getAttribute('data-daily-square-way')).toBe('NE');
    // No emoji: they sat in grey boxes on some phones
    expect(marks.textContent).not.toMatch(/[\u{1F7E5}-\u{1F7E9}]/u);
    const guesses = [...marks.querySelectorAll('li')];
    expect(guesses.map((li) => li.querySelector('.sr-only').textContent)).toEqual([
      'Guess 1, Spain: 2,500 km away, to the north-east.',
      'Guess 2, Sweden: 400 km away, to the east.',
      'Guess 3, Finland: right!',
    ]);
    expect(guesses[0].getAttribute('title')).toBe('Guess 1, Spain: 2,500 km away, to the north-east.');
  });

  it('says a guess’s distance in the viewer’s unit', () => {
    render(<DailyHistoryItem entry={entry({ guesses: [miss('ES', 'NE', 1000), right('FI')] })} model={MODEL} unit='miles' />);
    expect(item().querySelector('[data-daily-history-marks] li .sr-only').textContent).toBe('Guess 1, Spain: 621 miles away, to the north-east.');
  });

  it('says a game lost, and one left unfinished', () => {
    const { unmount } = render(<DailyHistoryItem entry={entry({ guesses: Array(6).fill(miss('SE', 'E')), won: false })} model={MODEL} />);
    expect(item().getAttribute('data-result')).toBe('lost');
    expect(item().className).not.toContain('stub-ticket-you');
    expect(item().querySelector('[data-daily-history-stamp]').textContent).toBe('Lost');
    expect(item().querySelector('[data-daily-history-result] .sr-only').textContent).toBe('Lost: not found in 6 guesses');
    expect(item().querySelector('[data-daily-history-guesses]').textContent).toBe('6 of 6');
    unmount();
    render(<DailyHistoryItem entry={entry({ guesses: [miss('SE', 'E')], done: false, won: false })} model={MODEL} />);
    expect(item().getAttribute('data-result')).toBe('unfinished');
    expect(item().querySelector('[data-daily-history-stamp]').textContent).toBe('Unfinished');
    expect(item().querySelector('[data-daily-history-result] .sr-only').textContent).toBe('Not finished: 1 of 6 guesses');
  });

  it('says the day it was played where that was noted', () => {
    render(<DailyHistoryItem entry={entry({ playedAt: Date.parse('2026-12-10T12:00:00Z') })} model={MODEL} />);
    expect(item().querySelector('[data-daily-history-day]').textContent).toBe('Played Thu 10 Dec 2026');
  });

  it('says “That day’s landmark” when the landmark isn’t known, with a landmark on the stub', () => {
    render(<DailyHistoryItem entry={entry()} model={null} />);
    expect(item().querySelector('[data-daily-history-place]').textContent).toBe('That day’s landmark');
    expect(item().querySelector('img')).toBeNull();
    expect(item().querySelector('[data-daily-history-stub] svg').getAttribute('aria-hidden')).toBe('true');
  });
});
