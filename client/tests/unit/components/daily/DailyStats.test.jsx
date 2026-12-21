// The daily landmark's record as a passport postmark (21 Dec 2026, the user's wish: "a stamp like
// at the top of the stats panel", in place of the navy and burgundy box): the four names on the
// ring, each figure large in its quarter, the record read as a list.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import DailyStats from '@/components/daily/DailyStats';

const STATS = { played: 4, won: 3, streak: 2, best: 3 };
const cells = () => [...document.querySelectorAll('[data-daily-stats] [data-daily-stat]')];
const figures = () => [...document.querySelectorAll('[data-stamp-figure]')];

describe('the record', () => {
  it('reads as a list: each figure’s name and its number', () => {
    render(<DailyStats stats={STATS} />);
    const list = document.querySelector('[data-daily-stats] dl');
    expect(list.getAttribute('aria-label')).toBe('Your record');
    expect(cells().map((cell) => cell.getAttribute('data-daily-stat'))).toEqual(['played', 'won', 'streak', 'best']);
    expect(cells().map((cell) => cell.querySelector('dt').textContent)).toEqual(['Played', 'Won', 'Streak', 'Best streak']);
    expect(cells().map((cell) => cell.querySelector('dd').textContent)).toEqual(['4', '3', '2', '3']);
  });

  it('draws a postmark: the names on the ring, a dot at each compass point, the cross and the waves', () => {
    render(<DailyStats stats={STATS} />);
    const svg = document.querySelector('[data-daily-stats] svg');
    // The picture is hidden from screen readers: the list says it all
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect([...svg.querySelectorAll('textPath')].map((path) => [path.textContent, path.getAttribute('startOffset')])).toEqual([
      ['PLAYED', '25%'],
      ['WON', '75%'],
      ['STREAK', '25%'],
      ['BEST STREAK', '75%'],
    ]);
    expect(svg.querySelectorAll('[data-stamp-dot]')).toHaveLength(4);
    expect(svg.querySelectorAll('[data-stamp-cross] path')).toHaveLength(4);
    expect(svg.querySelectorAll('[data-stamp-waves] path')).toHaveLength(8);
  });

  it('puts each figure in its quarter, under its name', () => {
    render(<DailyStats stats={STATS} />);
    // Played top left, Won top right, Streak bottom left, Best streak bottom right of the middle (100, 100)
    expect(figures().map((figure) => [figure.getAttribute('data-stamp-figure'), figure.textContent])).toEqual([
      ['played', '4'],
      ['won', '3'],
      ['streak', '2'],
      ['best', '3'],
    ]);
    const sides = figures().map((figure) => [Math.sign(figure.getAttribute('x') - 100), Math.sign(figure.getAttribute('y') - 100)]);
    expect(sides).toEqual([
      [-1, -1],
      [1, -1],
      [-1, 1],
      [1, 1],
    ]);
  });

  it('draws a long figure smaller, so it stays inside its quarter', () => {
    render(<DailyStats stats={{ played: 1234, won: 987, streak: 45, best: 6 }} />);
    expect(figures().map((figure) => Number(figure.getAttribute('font-size')))).toEqual([17, 22, 30, 34]);
  });

  it('shows noughts before the first day is finished', () => {
    render(<DailyStats stats={{ played: 0, won: 0, streak: 0, best: 0 }} />);
    expect(cells().map((cell) => cell.querySelector('dd').textContent)).toEqual(['0', '0', '0', '0']);
    expect(figures().map((figure) => figure.textContent)).toEqual(['0', '0', '0', '0']);
  });
});
