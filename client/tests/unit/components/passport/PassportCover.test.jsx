import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import PassportCover from '@/components/passport/PassportCover';

const MAP = { name: 'Our trips', plan: { id: 'PREMIUM' } };

describe('PassportCover', () => {
  it('in the book, is a section named by its “Passport” heading, half the book wide on wide screens', () => {
    const { container } = render(<PassportCover map={MAP} headingId='cover-title' />);
    const cover = container.querySelector('[data-cover]');
    expect(cover.tagName).toBe('SECTION');
    expect(cover.getAttribute('aria-labelledby')).toBe('cover-title');
    expect(container.querySelector('h2#cover-title').textContent).toBe('Passport');
    expect(cover.className).toContain('md:w-1/2');
    expect(cover.getAttribute('aria-hidden')).toBeNull();
  });

  // The map's welcome (19 Dec 2026): a closed passport on its own
  it('as a picture, is hidden from screen readers, with no heading, the shape of a passport at every width', () => {
    const { container } = render(<PassportCover map={MAP} picture />);
    const cover = container.querySelector('[data-cover]');
    expect(cover.tagName).toBe('DIV');
    expect(cover.getAttribute('aria-hidden')).toBe('true');
    expect(cover.getAttribute('aria-labelledby')).toBeNull();
    expect(container.querySelector('h2')).toBeNull();
    expect(cover.textContent).toContain('Passport');
    expect(cover.textContent).toContain('First Class');
    expect(cover.className).toContain('aspect-[88/125]');
    expect(cover.className).not.toContain('md:');
  });
});
