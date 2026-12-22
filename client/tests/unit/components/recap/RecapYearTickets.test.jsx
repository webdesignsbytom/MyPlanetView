import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import RecapYearTickets from '@/components/recap/RecapYearTickets';

// 22 Dec 2026, the user's wish: the year in travel's years as little tickets, in place of a dropdown
describe('RecapYearTickets', () => {
  const draw = (props = {}) => render(<RecapYearTickets years={[2026, 2025, 2023]} value={2025} onChange={vi.fn()} {...props} />);
  const tickets = (container) => [...container.querySelectorAll('[data-recap-year]')];

  it('draws a ticket a year in the order given, in a group named Year', () => {
    const { container } = draw();
    expect(container.querySelector('[role="group"]').getAttribute('aria-label')).toBe('Year');
    expect(tickets(container).map((ticket) => ticket.querySelector('button').textContent)).toEqual(['2026', '2025', '2023']);
  });

  it('presses the year showing, burgundy, the others plain tickets that lighten when pointed at', () => {
    const { container } = draw();
    const [first, chosen] = tickets(container);
    expect(chosen.querySelector('button').getAttribute('aria-pressed')).toBe('true');
    expect(chosen.className).toContain('stub-ticket-picked');
    expect(first.querySelector('button').getAttribute('aria-pressed')).toBe('false');
    expect(first.className).toContain('stub-ticket-link');
  });

  it('gives the year pressed', () => {
    const onChange = vi.fn();
    const { container } = draw({ onChange });
    fireEvent.click(container.querySelector('[data-recap-year="2023"] button'));
    expect(onChange).toHaveBeenCalledWith(2023);
  });

  // The same day, the user's wish: arrows in place of a scrollbar, hidden where there's nowhere to go
  describe('the row’s arrows', () => {
    // The row as the browser would lay it out: `width` of tickets in `seen` of room, scrolled to `left`
    const lay = (box, { width, seen, left = 0 }) => {
      let at = left;
      Object.defineProperty(box, 'scrollWidth', { configurable: true, get: () => width });
      Object.defineProperty(box, 'clientWidth', { configurable: true, get: () => seen });
      Object.defineProperty(box, 'scrollLeft', {
        configurable: true,
        get: () => at,
        set: (v) => {
          at = v;
        },
      });
      box.scrollBy = vi.fn(({ left: by }) => {
        at += by;
      });
      fireEvent.scroll(box);
    };
    const arrows = (container) => Object.fromEntries([...container.querySelectorAll('[data-recap-years-arrow]')].map((a) => [a.dataset.recapYearsArrow, a]));

    it('has none while the row fits, and no scrollbar on it', () => {
      const { container } = draw();
      const box = container.querySelector('[data-recap-years]');
      lay(box, { width: 300, seen: 300 });
      expect(container.querySelector('[data-recap-years-arrow]')).toBeNull();
      expect(box.className).toContain('nophone:[scrollbar-width:none]');
    });

    it('hides the arrow towards an end it’s at, keeping its room, and moves the row a view less a ticket', () => {
      const { container } = draw();
      const box = container.querySelector('[data-recap-years]');
      lay(box, { width: 800, seen: 300 });
      let { back, more } = arrows(container);
      expect(back.className).toContain('invisible');
      expect(back.querySelector('button').disabled).toBe(true);
      expect(more.className).not.toContain('invisible');
      expect(more.querySelector('button').getAttribute('aria-label')).toBe('Older years');
      fireEvent.click(more.querySelector('button'));
      expect(box.scrollBy).toHaveBeenCalledWith(expect.objectContaining({ left: 180 }));
      // At the far end: back shows, more hides
      box.scrollLeft = 500;
      fireEvent.scroll(box);
      ({ back, more } = arrows(container));
      expect(back.className).not.toContain('invisible');
      expect(back.querySelector('button').getAttribute('aria-label')).toBe('Newer years');
      expect(more.className).toContain('invisible');
      fireEvent.click(back.querySelector('button'));
      expect(box.scrollBy).toHaveBeenLastCalledWith(expect.objectContaining({ left: -180 }));
    });
  });

  it('two rows scrolling down on a phone, one row scrolling sideways wider', () => {
    const { container } = draw();
    const box = container.querySelector('[data-recap-years]');
    expect(box.className).toContain('overflow-y-auto');
    expect(box.className).toContain('max-h-[6.125rem]');
    expect(box.className).toContain('nophone:grid-flow-col');
    expect(box.className).toContain('nophone:overflow-x-auto');
  });
});
