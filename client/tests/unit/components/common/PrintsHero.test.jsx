// A page's top in the bucket list's look (src/components/common/PrintsHero.jsx: the bucket list's,
// 16 Dec 2026, and the FAQ's, 17 Dec 2026), and its pieces: the lined kicker and the compass rose
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import PrintsHero, { POSTMARK_PLACE } from '@/components/common/PrintsHero';
import LinedKicker from '@/components/common/LinedKicker';
import CompassRose from '@/components/common/CompassRose';

const picture = (key) => ({ key, avif: `${key}.avif 640w`, webp: `${key}.webp 640w`, src: `${key}.webp` });
const show = (props = {}) =>
  render(
    <PrintsHero
      name='test'
      headingId='test-title'
      kicker='A kicker'
      title='Title'
      lines={['First line.', 'Second line.']}
      linesId='test-lines'
      pictures={[picture('front'), picture('back')]}
      postmark={<img src='postmark.png' alt='' className={POSTMARK_PLACE} data-test-postmark='' />}
      {...props}
    />,
  );

describe('PrintsHero', () => {
  it('has the page’s h1, its kicker between lines and its lines, each on a line of its own', () => {
    const { container } = show();
    const hero = container.querySelector('header[data-test-hero]');
    expect(hero.querySelector('h1#test-title').textContent).toBe('Title');
    expect(hero.querySelector('p').textContent).toBe('A kicker');
    const lines = hero.querySelector('#test-lines');
    expect(lines.textContent).toBe('First line. Second line.');
    expect([...lines.querySelectorAll('span.block')].map((s) => s.textContent)).toEqual(['First line.', 'Second line.']);
    // In the ground's colours (navy on the paper in light mode, cream on the leather in dark),
    // the words level with the prints' middle
    expect(hero.className).toContain('text-ground-ink');
    expect(hero.className).toContain('items-center');
  });

  it('draws two prints back to front, 3:2, under the page’s postmark, all hidden from screen readers', () => {
    const { container } = show();
    const prints = container.querySelector('[data-test-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    expect(prints.className).toContain('aspect-[2/1]');
    expect([...prints.querySelectorAll('[data-test-print]')].map((p) => p.getAttribute('data-test-print'))).toEqual(['back', 'front']);
    expect(prints.querySelectorAll('.deckle-print .aspect-\\[3\\/2\\]')).toHaveLength(2);
    expect(prints.lastElementChild.hasAttribute('data-test-postmark')).toBe(true);
    for (const img of prints.querySelectorAll('[data-test-print] img')) expect(img.getAttribute('alt')).toBe('');
  });

  // The FAQ's (17 Dec 2026, the user's wishes: three pictures of the site, the words at the top)
  it('draws three prints in a taller box, in the photos’ own shape, its words at the top', () => {
    const { container } = show({ pictures: [picture('one'), picture('two'), picture('three')], photoAspect: '2/1', wordsAt: 'top' });
    const prints = container.querySelector('[data-test-prints]');
    expect(prints.className).toContain('aspect-[8/5]');
    expect([...prints.querySelectorAll('[data-test-print]')].map((p) => p.getAttribute('data-test-print'))).toEqual(['three', 'two', 'one']);
    expect(prints.querySelectorAll('.deckle-print .aspect-\\[2\\/1\\]')).toHaveLength(3);
    // Each in its own place
    const places = [...prints.querySelectorAll('[data-test-print]')].map((p) => p.className);
    expect(new Set(places).size).toBe(3);
    expect(container.querySelector('header').className).toContain('items-start');
  });

  // 17 Dec 2026, the user's wish: the About page's curved gold underline under every title
  it('underlines its title with the gold swash, in the ground’s colours', () => {
    const { container } = show();
    const h1 = container.querySelector('h1');
    expect(h1.className).toContain('text-ground-title');
    const swash = h1.nextElementSibling;
    expect(swash.hasAttribute('data-gold-swash')).toBe(true);
    expect(swash.getAttribute('class')).toContain('text-ground-gold');
  });
});

describe('LinedKicker', () => {
  it('is its words between two decorative lines, on one line from sm', () => {
    const { container } = render(<LinedKicker size='small'>5 questions</LinedKicker>);
    const kicker = container.querySelector('p');
    expect(kicker.textContent).toBe('5 questions');
    const [left, words, right] = kicker.children;
    expect(left.getAttribute('aria-hidden')).toBe('true');
    expect(right.getAttribute('aria-hidden')).toBe('true');
    expect(words.className).toContain('sm:whitespace-nowrap');
    expect(kicker.className).toContain('uppercase');
  });
});

describe('CompassRose', () => {
  it('is a decorative drawing in the text’s colour, eight points, sized by its class', () => {
    const { container } = render(<CompassRose className='size-28 text-atlas-gold' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('class')).toBe('size-28 text-atlas-gold');
    expect(svg.querySelectorAll('polygon')).toHaveLength(16);
  });
});
