import React from 'react';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import PlaneArrow, { InlinePlaneArrow, PLANE_ARROW_PATH } from '@/components/common/PlaneArrow';

const css = readFileSync(path.resolve(import.meta.dirname, '../../../../src/styles/scrapbook.css'), 'utf8');

// 24 Dec 2026, the user's pick ("D2"): every arrow on the site is a jet with swept-back wings
describe('PlaneArrow', () => {
  it('draws the jet pointing right in the text’s colour, at 1.3em, hidden from screen readers', () => {
    const { container } = render(<PlaneArrow />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('data-plane-arrow')).toBe('right');
    expect(svg.getAttribute('viewBox')).toBe('0 0 24 24');
    expect(svg.getAttribute('fill')).toBe('currentColor');
    expect([svg.getAttribute('width'), svg.getAttribute('height')]).toEqual(['1.3em', '1.3em']);
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('focusable')).toBe('false');
    expect(svg.querySelector('path').getAttribute('d')).toBe(PLANE_ARROW_PATH);
    expect(svg.querySelector('path').hasAttribute('transform')).toBe(false);
    expect(svg.hasAttribute('class')).toBe(false);
  });

  it.each([
    ['left', 'rotate(180 12 12)'],
    ['up', 'rotate(270 12 12)'],
    ['down', 'rotate(90 12 12)'],
  ])('points %s by turning the jet inside its box', (way, turn) => {
    const { container } = render(<PlaneArrow way={way} className='size-4 rotate-45' data-test-way='' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('data-plane-arrow')).toBe(way);
    expect(svg.querySelector('path').getAttribute('transform')).toBe(turn);
    // The caller's classes (a size, the daily game's compass turn) stay on the whole icon
    expect(svg.getAttribute('class')).toBe('size-4 rotate-45');
    expect(svg.hasAttribute('data-test-way')).toBe(true);
  });

  it('stays hidden from screen readers whatever a caller passes', () => {
    const { container } = render(<PlaneArrow aria-hidden='false' />);
    expect(container.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });

  it('sits at the end of a line of words over spaces the underline runs under', () => {
    const { container } = render(
      <a href='/x'>
        Guess today’s landmark
        <InlinePlaneArrow />
      </a>,
    );
    const arrow = container.querySelector('[data-inline-plane-arrow]');
    expect(arrow.getAttribute('aria-hidden')).toBe('true');
    expect(arrow.className).toContain('whitespace-nowrap');
    // A no-break space before it, then the em and thin spaces it's drawn over
    expect(arrow.textContent).toBe('\u00A0\u2003\u2009');
    const plane = arrow.querySelector('svg[data-plane-arrow="right"]');
    expect(plane.closest('.absolute')).toBeTruthy();
    expect(container.querySelector('a').textContent).toBe('Guess today’s landmark\u00A0\u2003\u2009');
  });

  it('is the same shape as the scrapbook’s chalk list draws through a mask', () => {
    const rule = css.slice(css.indexOf(".scrap-page[data-paper='chalk'] .scrap-moments-list li::before"));
    expect(rule.slice(0, rule.indexOf('}'))).toContain(`d='${PLANE_ARROW_PATH}'`);
    expect(css).not.toMatch(/content: '→/);
  });
});
