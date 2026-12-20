import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import MonthStrip from '@/components/countries/MonthStrip';
import MonthStripSummary from '@/components/countries/MonthStripSummary';
import SeasonIcon from '@/components/countries/SeasonIcon';

const MONTHS = ['good', 'good', 'good', 'best', 'best', 'best', 'avoid', 'avoid', 'best', 'best', 'good', 'good'];

describe('MonthStrip', () => {
  it('is a list a screen reader reads in full, each month saying its rating in words', () => {
    const { container } = render(<MonthStrip months={MONTHS} label='France, month by month' />);
    const list = container.querySelector('ol');
    expect(list.getAttribute('aria-label')).toBe('France, month by month');
    expect(list.getAttribute('aria-hidden')).toBeNull();
    const items = [...list.querySelectorAll('li')];
    expect(items.length).toBe(12);
    // What's heard: the sr-only full name, then the rating (the short name is hidden)
    const heard = items.map((li) =>
      [...li.querySelectorAll(':scope > span')]
        .filter((span) => span.getAttribute('aria-hidden') !== 'true')
        .map((span) => span.textContent)
        .join(''),
    );
    expect(heard[0]).toBe('January: Good');
    expect(heard[3]).toBe('April: Best');
    expect(heard[6]).toBe('July: Avoid');
    expect(heard[11]).toBe('December: Good');
  });

  it('never rests on colour alone: a best month also has a star, and every month its word', () => {
    const { container } = render(<MonthStrip months={MONTHS} label='x' />);
    const items = container.querySelectorAll('li');
    expect(items[3].querySelector('svg')).toBeTruthy();
    expect(items[3].querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    expect(items[0].querySelector('svg')).toBeNull();
    expect(items[0].querySelector('span[aria-hidden="true"]').textContent).toBe('Jan');
    // Each rating has its own look, in the site's colours (19 Dec 2026, the user's wish: no green):
    // best the burgundy, good a tile, avoid a dashed edge with its name struck through
    expect(items[3].className).toContain('month-best');
    expect(items[0].className).toContain('month-good');
    expect(items[6].className).toContain('month-avoid');
    expect(items[6].querySelector('span[aria-hidden="true"]').className).toContain('line-through');
    expect(items[0].querySelector('span[aria-hidden="true"]').className).not.toContain('line-through');
    // The star beside the word on every screen: four to a row on a phone have the room (20 Dec
    // 2026, the user's wish: six to a row were cramped), all twelve from sm
    expect(items[3].querySelector('svg').getAttribute('class')).not.toContain('hidden');
    const strip = container.querySelector('ol[data-month-strip]').className.split(/\s+/);
    for (const part of ['grid-cols-4', 'sm:grid-cols-12']) expect(strip).toContain(part);
  });

  it('as a compact strip: initials, hidden from assistive tech, avoid months struck through', () => {
    const { container } = render(<MonthStrip months={MONTHS} compact />);
    const list = container.querySelector('ol');
    expect(list.getAttribute('aria-hidden')).toBe('true');
    const items = [...list.querySelectorAll('li')];
    expect(items.map((li) => li.textContent).join('')).toBe('JFMAMJJASOND');
    expect(items[6].className).toContain('line-through');
    expect(items[0].className).not.toContain('line-through');
  });
});

describe('MonthStripSummary', () => {
  it('says the best and the months to avoid, in short', () => {
    const { container } = render(<MonthStripSummary months={MONTHS} className='extra' />);
    expect(container.textContent).toBe('Best: Apr–Jun, Sep–Oct · Avoid: Jul–Aug');
    expect(container.querySelector('p').className).toContain('extra');
  });

  it('says no month stands out, and has no avoid part when none is to be avoided', () => {
    const { container } = render(<MonthStripSummary months={Array(12).fill('good')} />);
    expect(container.textContent).toBe('Best: no month stands out');
  });

  it('runs a best stretch over the new year as one', () => {
    const months = ['best', 'best', 'good', 'good', 'good', 'good', 'good', 'good', 'good', 'good', 'good', 'best'];
    const { container } = render(<MonthStripSummary months={months} />);
    expect(container.textContent).toBe('Best: Dec–Feb');
  });
});

describe('SeasonIcon', () => {
  const iconOf = (name) => render(<SeasonIcon name={name} />).container.querySelector('span');

  it('is decorative, an icon in a gold ring', () => {
    const span = iconOf('Spring');
    expect(span.getAttribute('aria-hidden')).toBe('true');
    expect(span.className).toContain('guide-ring');
    expect(span.querySelector('svg')).toBeTruthy();
  });

  it('matches a season by a word in its name, giving each its own icon', () => {
    expect(iconOf('Spring').getAttribute('data-season-icon')).toBe('spring');
    expect(iconOf('Dry season').getAttribute('data-season-icon')).toBe('sun');
    expect(iconOf('Summer').getAttribute('data-season-icon')).toBe('sun');
    expect(iconOf('Hot season').getAttribute('data-season-icon')).toBe('hot');
    expect(iconOf('Autumn').getAttribute('data-season-icon')).toBe('autumn');
    expect(iconOf('The monsoon').getAttribute('data-season-icon')).toBe('monsoon');
    expect(iconOf('Winter').getAttribute('data-season-icon')).toBe('winter');
  });

  it('gives "after the monsoon" its own sun behind a cloud, not the monsoon’s rain', () => {
    const after = iconOf('After the monsoon');
    const monsoon = iconOf('Monsoon');
    expect(after.getAttribute('data-season-icon')).toBe('between');
    expect(after.innerHTML).not.toBe(monsoon.innerHTML);
  });

  it('falls back on a sun behind a cloud for a name it doesn’t know', () => {
    const unknown = iconOf('Shoulder months');
    expect(unknown.getAttribute('data-season-icon')).toBe('between');
    expect(unknown.innerHTML).toBe(iconOf('Between the rains').innerHTML);
  });
});
