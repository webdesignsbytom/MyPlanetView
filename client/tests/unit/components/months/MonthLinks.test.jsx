import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import MonthLinks from '@/components/months/MonthLinks';

// The month pages this build has: drafts too, as on the dev server (utils/months/monthPages.js
// keeps only the checked ones for links), listed out of order
const { pages } = vi.hoisted(() => ({
  pages: [
    { month: 9, slug: 'september', status: 'checked' },
    { month: 1, slug: 'january', status: 'checked' },
    { month: 4, slug: 'april', status: 'draft' },
    { month: 6, slug: 'june', status: 'checked' },
  ],
}));
vi.mock('virtual:month-pages', () => ({ MONTH_PAGES: pages, HAS_MONTH_PAGES: true, loadMonthPage: vi.fn() }));

const show = (props) =>
  render(
    <MemoryRouter>
      <MonthLinks lead='Where to go, by month:' {...props} />
    </MemoryRouter>,
  );

const links = (container) => [...container.querySelectorAll('a')].map((a) => [a.textContent, a.getAttribute('href')]);

describe('MonthLinks', () => {
  it('links every published month in calendar order, never a draft', () => {
    const { container } = show();
    expect(links(container)).toEqual([
      ['January', '/where-to-go/january'],
      ['June', '/where-to-go/june'],
      ['September', '/where-to-go/september'],
    ]);
  });

  it('is a navigation landmark with its lead line', () => {
    const { container } = show();
    const nav = container.querySelector('nav');
    expect(nav.getAttribute('aria-label')).toBe('Where to go, month by month');
    expect(nav.querySelector('p').textContent).toBe('Where to go, by month:');
  });

  it('links only the months asked for, among the published ones', () => {
    const { container } = show({ months: [4, 6, 9] });
    expect(links(container)).toEqual([
      ['June', '/where-to-go/june'],
      ['September', '/where-to-go/september'],
    ]);
  });

  // Where to go next's this month and next (15 Dec 2026): December's next is January
  it('keeps the months asked for in the order given', () => {
    const { container } = show({ months: [9, 1] });
    expect(links(container)).toEqual([
      ['September', '/where-to-go/september'],
      ['January', '/where-to-go/january'],
    ]);
  });

  // 15 Dec 2026, the user's report: six to a row by the screen's width squeezed a narrow
  // panel's months out of their boxes; the room it's in decides, each box fitting "September"
  it('lays its months out by the room it has, never more than six to a row', () => {
    const { container } = show();
    expect(container.querySelector('ul').className).toContain('grid-cols-[repeat(auto-fill,minmax(max(5rem,calc((100%_-_2.5rem)/6)),1fr))]');
  });

  // 22 Dec 2026: Where to go next's two pills, side by side in its narrow panel
  it('takes the columns it is given instead', () => {
    const { container } = show({ months: [1, 6], look: 'pill', columns: 'grid-cols-2' });
    const list = container.querySelector('ul');
    expect(list.className).toContain('grid-cols-2');
    expect(list.className).not.toContain('auto-fill');
    expect(links(container)).toEqual([
      ['Jan', '/where-to-go/january'],
      ['Jun', '/where-to-go/june'],
    ]);
  });

  // 24 Dec 2026, the user's wish: "September" ran under a pill's arrow
  it('writes a pill’s month in three letters, the link named with the whole month', () => {
    const { container } = show({ months: [1, 6], look: 'pill' });
    const pills = [...container.querySelectorAll('a')];
    expect(pills.map((a) => a.querySelector('span').textContent)).toEqual(['Jan', 'Jun']);
    expect(pills.map((a) => a.getAttribute('aria-label'))).toEqual(['January', 'June']);
  });

  // 17 Dec 2026, the user's report: in capitals at the body's size they ran out of their boxes
  it('writes the names small and as written, never in capitals', () => {
    const { container } = show();
    for (const link of container.querySelectorAll('a')) {
      const classes = link.getAttribute('class').split(' ');
      expect(classes).toContain('text-sm');
      expect(classes).toContain('whitespace-nowrap');
      expect(classes).not.toContain('uppercase');
    }
  });

  it('draws nothing when none of the months asked for is published', () => {
    const { container } = show({ months: [4, 12] });
    expect(container.innerHTML).toBe('');
  });
});
