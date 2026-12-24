import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import HomeTravelRow from '@/components/home/HomeTravelRow';

// 24 Dec 2026, the user's wish: "a row of 4 images just like this from the challenges page" between
// the members' words and the questions, its stamps "diffenet ones but same positions"
describe('HomeTravelRow', () => {
  it('lays four of the home page’s own photos in a row, only pictures, fetched as they near', () => {
    const { container } = render(<HomeTravelRow />);
    const row = container.querySelector('[data-home-row-prints]');
    expect(row.getAttribute('aria-hidden')).toBe('true');
    const prints = [...row.querySelectorAll('[data-home-row-print]')];
    // Cuernos del Paine, Hawa Mahal, Uluru and the Mamanuca Islands (drawn in the row's own order)
    expect(prints.map((print) => print.dataset.homeRowPrint).sort()).toEqual(['036', '152', '242', '356']);
    for (const print of prints) {
      const img = print.querySelector('img');
      expect(img.getAttribute('loading')).toBe('lazy');
      expect(img.getAttribute('alt')).toBe('');
      expect(print.querySelector('source[type="image/avif"]')).not.toBeNull();
    }
  });

  it('stamps them in the challenges page’s places with stamps of their own', () => {
    const { container } = render(<HomeTravelRow />);
    expect([...container.querySelectorAll('[data-home-row-stamp]')].map((stamp) => stamp.dataset.homeRowStamp)).toEqual(['CL', 'IN']);
    expect([...container.querySelectorAll('[data-home-row-postmark]')].map((mark) => mark.dataset.homeRowPostmark)).toEqual(['horizon', 'wide', 'island']);
    // The challenges page's places: Chile's in Mongolia's, India's in Turkey's
    expect(container.querySelector('[data-home-row-stamp="CL"]').getAttribute('class')).toContain('sm:bottom-[-2%] sm:left-[-1%]');
    expect(container.querySelector('[data-home-row-stamp="IN"]').getAttribute('class')).toContain('lg:left-[25%] lg:top-[-9%]');
    // and none of the challenges page's words
    expect(container.textContent).not.toMatch(/RACE YOUR|THE GREAT|AROUND THE|MONGOLIA|TURKEY/);
  });
});
