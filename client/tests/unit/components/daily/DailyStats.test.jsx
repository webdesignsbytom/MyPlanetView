// The daily landmark's record (the user's drawing, 19 Dec 2026): four figures in one box, the
// days on the navy and the runs on the burgundy, each with its icon.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyStats from '@/components/daily/DailyStats';

const STATS = { played: 4, won: 3, streak: 2, best: 3 };
const cells = () => [...document.querySelectorAll('[data-daily-stats] > div')];

describe('the record', () => {
  it('names each figure and gives its number', () => {
    render(<DailyStats stats={STATS} />);
    const stats = document.querySelector('[data-daily-stats]');
    expect(stats.getAttribute('aria-label')).toBe('Your record');
    expect(cells().map((cell) => cell.getAttribute('data-daily-stat'))).toEqual(['played', 'won', 'streak', 'best']);
    expect(cells().map((cell) => cell.querySelector('dt').textContent)).toEqual(['Played', 'Won', 'Streak', 'Best streak']);
    expect(cells().map((cell) => cell.querySelector('dd').textContent)).toEqual(['4', '3', '2', '3']);
  });

  it('draws the days on the navy, the runs on the burgundy, an icon each and a line in each row', () => {
    render(<DailyStats stats={STATS} />);
    expect(cells().map((cell) => (cell.className.includes('bg-(--cover-burgundy)') ? 'burgundy' : 'navy'))).toEqual(['navy', 'navy', 'burgundy', 'burgundy']);
    // A gold line before each row's second figure only
    expect(cells().map((cell) => cell.className.includes('before:bg-(--atlas-gold)'))).toEqual([false, true, false, true]);
    // Each name has its icon, unread
    for (const cell of cells()) expect(cell.querySelector('dt svg').getAttribute('aria-hidden')).toBe('true');
  });

  it('shows noughts before the first day is finished', () => {
    render(<DailyStats stats={{ played: 0, won: 0, streak: 0, best: 0 }} />);
    expect(cells().map((cell) => cell.querySelector('dd').textContent)).toEqual(['0', '0', '0', '0']);
  });
});
