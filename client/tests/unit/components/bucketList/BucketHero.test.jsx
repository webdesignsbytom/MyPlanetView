// The bucket list page's hero (src/components/bucketList/BucketHero.jsx; 16 Dec 2026, the user's
// design): the page's one h1 with its words, two photos on prints under a postmark, no credits.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import BucketHero from '@/components/bucketList/BucketHero';

describe('BucketHero', () => {
  it('has the page’s one h1, its kicker and its two lines', () => {
    const { container } = render(<BucketHero headingId='bucket-title' />);
    const h1s = container.querySelectorAll('h1');
    expect(h1s).toHaveLength(1);
    expect(h1s[0].textContent).toBe('Bucket list');
    expect(h1s[0].id).toBe('bucket-title');
    const hero = container.querySelector('[data-bucket-hero]');
    expect(hero.textContent).toContain('One day, someday');
    expect(hero.textContent).toContain('Life is full of extraordinary experiences. Make a list of the ones you want to make your own.');
  });

  it('shows its two photos on prints under the postmark, hidden from screen readers, with no credit line', () => {
    const { container } = render(<BucketHero headingId='bucket-title' />);
    const prints = container.querySelector('[data-bucket-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    expect([...prints.querySelectorAll('[data-bucket-print]')].map((p) => p.getAttribute('data-bucket-print'))).toEqual(['alhambra', 'ha-long-bay']);
    for (const img of prints.querySelectorAll('img')) expect(img.getAttribute('alt')).toBe('');
    // The user's own postmark, a picture built into the site, with nothing behind it
    const postmark = prints.querySelector('img[data-bucket-postmark]');
    expect(postmark.getAttribute('src')).toContain('travel-postmark-640');
    expect(postmark.className).not.toMatch(/\bbg-/);
    // The user's wish: no photo credits in the hero (its photos need none)
    expect(container.textContent).not.toMatch(/Photos?:/);
    expect(container.querySelectorAll('a')).toHaveLength(0);
  });
});
