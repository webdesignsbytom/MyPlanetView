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

  it('shows its three photos on prints under the postmark, hidden from screen readers, with no credit line', () => {
    const { container } = render(<BucketHero headingId='bucket-title' />);
    const prints = container.querySelector('[data-bucket-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    // Back to front: the third, the smallest, in front of the other two (20 Dec 2026, the user's
    // wishes), nearer the middle before lg and low on the left from lg
    const drawn = [...prints.querySelectorAll('[data-bucket-print]')];
    // Machu Picchu, the tiger and the skydive (20 Dec 2026, the user's wishes: the tiger in the
    // middle, Machu Picchu in the dolphins' place)
    expect(drawn.map((p) => p.getAttribute('data-bucket-print'))).toEqual(['machu-picchu', 'tiger-in-snow', 'tandem-skydive']);
    const third = drawn[2].className;
    expect(third).toContain('left-[22%]');
    expect(third).toContain('w-[42%]');
    expect(third).toContain('lg:left-[3%]');
    expect(third).toContain('lg:w-[38%]');
    expect(prints.className).toContain('aspect-[4/3]');
    expect(prints.className).toContain('lg:aspect-[16/10]');
    for (const img of prints.querySelectorAll('img')) expect(img.getAttribute('alt')).toBe('');
    // The user's own postmark, a picture built into the site, with nothing behind it
    const postmark = prints.querySelector('img[data-bucket-postmark]');
    expect(postmark.getAttribute('src')).toContain('travel-postmark-640');
    expect(postmark.className).not.toMatch(/\bbg-/);
    // A second, red, on the third print's corner (20 Dec 2026, the user's wish)
    const second = prints.querySelector('svg[data-bucket-postmark-second]');
    expect(second.getAttribute('class')).toContain('postmark-red');
    expect(second.textContent).toContain('ONE DAY');
    expect(second.textContent).toContain('SOMEDAY');
    // A third, green, on the prints' left side by the skydive's print (20 Dec 2026, the user's wish):
    // Peru's country stamp, for Machu Picchu (22 Dec 2026, the user's wish: "a combination of these
    // country stamps and the little stamps")
    expect(prints.querySelector('[data-bucket-postmark-third]')).toBeNull();
    const peru = prints.querySelector('svg[data-bucket-stamp="PE"]');
    expect(peru.getAttribute('class')).toContain('lg:left-[-6%]');
    expect(peru.getAttribute('class')).toContain('stamp-cream-in-dark');
    expect(peru.querySelector('[class*="stroke-poster-green"]')).not.toBeNull();
    // Bigger since 23 Dec 2026, and a blue "Once in a lifetime" under the tiger's foot, the ink the
    // others lack (the user's wish: the daily landmark's mix of stamps)
    expect(peru.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['w-[33%]', 'lg:w-[22%]']));
    const lifetime = prints.querySelector('svg[data-bucket-postmark-lifetime]');
    expect(lifetime.textContent).toContain('LIFETIME');
    expect(lifetime.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['postmark-blue', 'right-[3%]', 'top-[72%]', 'lg:left-[57%]', 'lg:top-[71%]']));
    expect(lifetime.querySelector('[data-postmark-middle="globe"]')).not.toBeNull();
    // The user's wish: no photo credits in the hero (its photos need none)
    expect(container.textContent).not.toMatch(/Photos?:/);
    expect(container.querySelectorAll('a')).toHaveLength(0);
  });
});
