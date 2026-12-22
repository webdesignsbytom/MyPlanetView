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
  it('puts a trail over its kicker, and fills each frame with its photo whatever its shape', () => {
    // The month pages' breadcrumbs, and their guide photos, which aren't all 3:2 (21 Dec 2026)
    const { container } = show({ trail: <nav data-test-trail=''>Back</nav> });
    const words = container.querySelector('[data-words-align]');
    expect(words.firstElementChild.hasAttribute('data-test-trail')).toBe(true);
    for (const picture of container.querySelectorAll('[data-test-print] picture')) expect(picture.className).toContain('size-full');
  });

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
    // Each a hero's print, whose white edge is thinner on a phone (styles/prints.css)
    expect(prints.querySelectorAll('.deckle-print.deckle-print-hero')).toHaveLength(2);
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

  // The FAQ's (19 Dec 2026, the user's wishes: "4 photos", and the words "down a 1/3")
  it('draws four prints in two rows, the front one last, its words a third of the way down', () => {
    const { container } = show({ pictures: [picture('one'), picture('two'), picture('three'), picture('four')], photoAspect: '2/1', wordsAt: 'third' });
    const prints = container.querySelector('[data-test-prints]');
    expect(prints.className).toContain('aspect-[16/9]');
    expect([...prints.querySelectorAll('[data-test-print]')].map((p) => p.getAttribute('data-test-print'))).toEqual(['four', 'three', 'two', 'one']);
    const places = [...prints.querySelectorAll('[data-test-print]')].map((p) => p.className);
    expect(new Set(places).size).toBe(4);
    // The words in the middle of three rows as tall as the prints, a share of the room above and
    // two below; before lg as ever, over the prints
    const header = container.querySelector('header');
    expect(header.className).toContain('items-start');
    const column = header.querySelector('[data-words-at="third"]');
    expect(column.className).toContain('lg:self-stretch');
    expect(column.className).toContain('lg:grid-rows-[1fr_auto_2fr]');
    expect(column.firstElementChild.className).toContain('lg:row-start-2');
    expect(column.querySelector('h1#test-title')).toBeTruthy();
  });

  it('keeps the words where they were for the other places', () => {
    for (const wordsAt of ['top', 'middle']) {
      const { container, unmount } = show({ wordsAt });
      expect(container.querySelector('[data-words-at]')).toBeNull();
      expect(container.querySelector('header').className).toContain(wordsAt === 'top' ? 'items-start' : 'items-center');
      unmount();
    }
  });

  // Vs mode's (19 Dec 2026, the user's wish: "like the bucket list page, but with text in the
  // center and a image either side")
  it('with printsAt sides, puts the words in the middle and a print either side, left then right', () => {
    const { container } = show({ printsAt: 'sides', postmark: null, pictures: [picture('left'), picture('right')] });
    const hero = container.querySelector('header[data-test-hero]');
    const [words, prints] = hero.children;
    // The words first, centred, in the middle column from lg
    expect(words.querySelector('h1#test-title').textContent).toBe('Title');
    expect(words.className).toContain('text-center');
    expect(words.className).toContain('lg:col-start-2');
    expect(words.querySelector('#test-lines').textContent).toBe('First line. Second line.');
    expect(hero.className).toContain('lg:grid-cols-[minmax(0,1fr)_minmax(min-content,1.15fr)_minmax(0,1fr)]');
    // The prints' box: hidden from screen readers, see-through to presses, the whole row from lg,
    // its two prints in the outer columns, in the flow and tilted apart
    expect(prints.hasAttribute('data-test-prints')).toBe(true);
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    expect(prints.className).toContain('pointer-events-none');
    expect(prints.className).toContain('lg:grid-cols-subgrid');
    const [left, right] = prints.querySelectorAll('[data-test-print]');
    expect([left.getAttribute('data-test-print'), right.getAttribute('data-test-print')]).toEqual(['left', 'right']);
    expect(left.className).toContain('lg:col-start-1');
    expect(left.className).toContain('-rotate-6');
    expect(right.className).toContain('lg:col-start-3');
    expect(right.className).toContain('rotate-[5deg]');
    for (const print of [left, right]) {
      expect(print.className).toContain('relative');
      expect(print.className).not.toContain('absolute');
    }
    // Under the words, side by side with no gap and each reaching into the other's half, so they
    // overlap slightly (19 Dec 2026, the user's wish); from lg each fills its own column
    expect(prints.className).toMatch(/(^| )gap-0( |$)/);
    expect(prints.className).toContain('lg:gap-12');
    expect(left.className).toContain('w-[104%]');
    expect(right.className).toContain('w-[104%]');
    expect(right.className).toContain('-ml-[4%]');
    for (const print of [left, right]) expect(print.className).toContain('lg:w-full');
    expect(right.className).toContain('lg:ml-0');
  });

  // The daily landmark's (21 Dec 2026, the user's wish: "3 smaller images on each side of the text")
  it('with printsAt sides and six pictures, puts three smaller prints either side, each side’s stamps in its box', () => {
    const six = ['a', 'b', 'c', 'd', 'e', 'f'].map(picture);
    const { container } = show({
      printsAt: 'sides',
      postmark: null,
      pictures: six,
      sidePostmarks: { left: <span data-left-stamp='' />, right: <span data-right-stamp='' /> },
    });
    const prints = container.querySelector('[data-test-prints]');
    const sides = [...prints.querySelectorAll('[data-test-side]')];
    expect(sides.map((side) => side.getAttribute('data-test-side'))).toEqual(['left', 'right']);
    const [left, right] = sides;
    // The left side's three from the top, then the right side's, in the outer columns from lg
    expect([...left.querySelectorAll('[data-test-print]')].map((print) => print.getAttribute('data-test-print'))).toEqual(['a', 'b', 'c']);
    expect([...right.querySelectorAll('[data-test-print]')].map((print) => print.getAttribute('data-test-print'))).toEqual(['d', 'e', 'f']);
    expect(left.className).toContain('lg:col-start-1');
    expect(right.className).toContain('lg:col-start-3');
    // From sm each placed in its side's box, stepping down it, the right side the left turned round
    const placeOf = (side) => [...side.querySelectorAll('[data-test-print]')].map((print) => print.className);
    expect(placeOf(left).every((names) => names.includes('absolute'))).toBe(true);
    expect(placeOf(left)[0]).toContain('sm:left-0 sm:top-0');
    expect(placeOf(right)[0]).toContain('sm:right-0');
    expect(placeOf(left)[2]).toContain('sm:top-[64%]');
    // The middle ones, nearest the words, the biggest and in front (21 Dec 2026, the user's wish:
    // "make the middle images bigger")
    expect(placeOf(left)[1]).toContain('sm:w-[78%]');
    expect(placeOf(right)[1]).toContain('sm:w-[78%]');
    expect(placeOf(left)[1]).toContain('z-10');
    expect(placeOf(right)[1]).toContain('sm:z-10');
    for (const names of [placeOf(left)[0], placeOf(left)[2]]) expect(names).not.toContain('z-10');
    // Drawn at their own small size, so a browser fetches the smaller copy
    const sizesOf = (side) => [...side.querySelectorAll('img')].map((img) => img.getAttribute('sizes'));
    expect(sizesOf(left)).toEqual([
      '(min-width: 1024px) 260px, (min-width: 640px) 30vw, 46vw',
      '(min-width: 1024px) 330px, (min-width: 640px) 36vw, 62vw',
      '(min-width: 1024px) 260px, (min-width: 640px) 30vw, 46vw',
    ]);
    // Each side's stamps inside its own box
    expect(left.querySelector('[data-left-stamp]')).toBeTruthy();
    expect(right.querySelector('[data-right-stamp]')).toBeTruthy();
    expect(left.querySelector('[data-right-stamp]')).toBeNull();
  });

  // The same day, the user's wish: "on small screens i think we will need just 5 images and
  // arranged from the center"
  it('on a phone lays five of the six out from the middle of one box, leaving one out', () => {
    const six = ['a', 'b', 'c', 'd', 'e', 'f'].map(picture);
    const { container } = show({ printsAt: 'sides', postmark: null, pictures: six });
    const prints = container.querySelector('[data-test-prints]');
    // One box below sm, each side's own stepping aside
    expect(prints.className).toContain('max-sm:block');
    expect(prints.className).toContain('max-sm:aspect-[10/9]');
    for (const side of prints.querySelectorAll('[data-test-side]')) expect(side.className).toContain('max-sm:contents');
    const print = (key) => prints.querySelector(`[data-test-print="${key}"]`);
    // The left side's middle one in the middle, the biggest
    expect(print('b').className).toContain('max-sm:left-[19%] max-sm:top-[26%] max-sm:w-[62%]');
    // The rest in the corners round it, but the left side's bottom one, left out and never
    // fetched there
    for (const key of ['a', 'd', 'e', 'f']) expect(print(key).className).toContain('max-sm:w-[46%]');
    expect(print('c').className).toContain('max-sm:hidden');
    expect(print('c').querySelector('img').getAttribute('loading')).toBe('lazy');
    expect(print('a').querySelector('img').getAttribute('loading')).toBeNull();
  });

  // Vs mode's (21 Dec 2026, the user's wish: "make it 4 images in both")
  it('with printsAt sides and four pictures, puts two either side, the lower one in front, each side’s stamps in its box', () => {
    const four = ['a', 'b', 'c', 'd'].map(picture);
    const { container } = show({
      printsAt: 'sides',
      postmark: null,
      pictures: four,
      sidePostmarks: { left: <span data-left-stamp='' />, right: <span data-right-stamp='' /> },
    });
    const prints = container.querySelector('[data-test-prints]');
    const [left, right] = [...prints.querySelectorAll('[data-test-side]')];
    expect([left, right].map((side) => side.getAttribute('data-test-side'))).toEqual(['left', 'right']);
    expect([...left.querySelectorAll('[data-test-print]')].map((print) => print.getAttribute('data-test-print'))).toEqual(['a', 'b']);
    expect([...right.querySelectorAll('[data-test-print]')].map((print) => print.getAttribute('data-test-print'))).toEqual(['c', 'd']);
    // Each side a square box in its outer column from lg
    expect(left.className).toContain('aspect-square');
    expect(left.className).toContain('lg:col-start-1');
    expect(right.className).toContain('lg:col-start-3');
    const placeOf = (side) => [...side.querySelectorAll('[data-test-print]')].map((print) => print.className);
    // The top one out towards the page's edge, the lower one nearer the words, in front
    expect(placeOf(left)[0]).toContain('sm:left-0 sm:top-0');
    expect(placeOf(left)[1]).toContain('sm:right-0 sm:top-[45%]');
    expect(placeOf(right)[0]).toContain('sm:right-0');
    expect(placeOf(right)[1]).toContain('sm:left-0');
    for (const side of [left, right]) {
      expect(placeOf(side)[1]).toContain('z-10');
      expect(placeOf(side)[0]).not.toContain('z-10');
    }
    for (const img of prints.querySelectorAll('img')) {
      expect(img.getAttribute('sizes')).toBe('(min-width: 1024px) 340px, (min-width: 640px) 36vw, 52vw');
      // None left out on a phone, so none waits to be fetched
      expect(img.getAttribute('loading')).toBeNull();
    }
    expect(left.querySelector('[data-left-stamp]')).toBeTruthy();
    expect(right.querySelector('[data-right-stamp]')).toBeTruthy();
    expect(left.querySelector('[data-right-stamp]')).toBeNull();
  });

  it('on a phone lays the four out as two rows of two in one box', () => {
    const four = ['a', 'b', 'c', 'd'].map(picture);
    const { container } = show({ printsAt: 'sides', postmark: null, pictures: four });
    const prints = container.querySelector('[data-test-prints]');
    expect(prints.className).toContain('max-sm:block');
    expect(prints.className).toContain('max-sm:aspect-[8/5]');
    for (const side of prints.querySelectorAll('[data-test-side]')) expect(side.className).toContain('max-sm:contents');
    const print = (key) => prints.querySelector(`[data-test-print="${key}"]`).className;
    // The two sides' top ones the top row, their lower ones the bottom row
    expect(print('a')).toContain('max-sm:left-0 max-sm:top-0');
    expect(print('c')).toContain('max-sm:right-0 max-sm:top-[3%]');
    expect(print('b')).toContain('max-sm:top-[46%]');
    expect(print('d')).toContain('max-sm:top-[49%]');
    for (const key of ['a', 'b', 'c', 'd']) expect(print(key)).not.toContain('max-sm:hidden');
  });

  it('keeps two pictures at the sides in one row at every width', () => {
    const { container } = show({ printsAt: 'sides', postmark: null, pictures: [picture('left'), picture('right')] });
    expect(container.querySelector('[data-test-prints]').className).not.toContain('max-sm:block');
  });

  it('with two pictures at the sides, draws them at the usual print size', () => {
    const { container } = show({ printsAt: 'sides', postmark: null, pictures: [picture('left'), picture('right')] });
    expect(container.querySelector('[data-test-side]')).toBeNull();
    expect(container.querySelector('[data-test-print] img').getAttribute('sizes')).toBe('(min-width: 1024px) 560px, 60vw');
  });

  // The passport's (19 Dec 2026): a map's own name for a title, and its switch under the lines
  it('sets a title of someone’s own smaller and wrapping, and puts its children under the lines', () => {
    const { container } = show({ titleSize: 'own', title: 'Tom & Gigie’s travels around the whole wide world', children: <select aria-label='Switch' /> });
    const h1 = container.querySelector('h1');
    expect(h1.className).toContain('break-words');
    expect(h1.className).not.toContain('whitespace-nowrap');
    // Sized for its widest word beside the prints from lg, never under 1.5rem (20 Dec 2026)
    expect(h1.style.getPropertyValue('--hero-title-lg')).toMatch(/^max\(1\.5rem, min\(3\.75rem, calc\(\(\(min\(100vw - 1\.5rem, 104rem\) - 10rem\) \* 0\.425\) \/ /);
    const words = h1.parentElement;
    expect(words.lastElementChild.tagName).toBe('SELECT');
    expect(words.lastElementChild.previousElementSibling.id).toBe('test-lines');
  });

  it('keeps the bucket list’s layout by default, its prints placed in their box', () => {
    const { container } = show();
    const print = container.querySelector('[data-test-print]');
    expect(print.className).toContain('absolute');
    expect(container.querySelector('header').firstElementChild.className).not.toContain('text-center');
    expect(container.querySelector('[data-words-align]').getAttribute('data-words-align')).toBe('start');
  });

  // The FAQ's (20 Dec 2026, the user's wish: "On phones the faq hero might as well have centered
  // text"): centred below sm, from the start beside the prints and on wider screens
  it('centres its words on phones when asked, from the start from sm', () => {
    const { container } = show({ centredOnPhones: true, wordsAt: 'third' });
    const words = container.querySelector('[data-words-align]');
    expect(words.getAttribute('data-words-align')).toBe('centred-on-phones');
    const classes = words.className.split(/\s+/);
    for (const name of ['justify-items-center', 'text-center', 'sm:justify-items-start', 'sm:text-start']) expect(classes).toContain(name);
    expect(classes).not.toContain('justify-items-start');
    expect(words.querySelector('h1#test-title')).toBeTruthy();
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

  // 20 Dec 2026, the user's report: each line as far from the words as the other
  it('lets the last letter’s blank spacing hang into the gap, so both lines are as far from the words', () => {
    const { container } = render(<LinedKicker>Frequently asked questions</LinedKicker>);
    const words = container.querySelector('[data-kicker-words]');
    expect(words.className.split(/\s+/)).toContain('-me-[var(--tracking-xl)]');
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
