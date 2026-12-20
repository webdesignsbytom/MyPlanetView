import React from 'react';
import { describe, expect, it } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { render } from '@testing-library/react';
import PageHero from '@/components/common/PageHero';
import ButtonLink from '@/components/common/ButtonLink';
import { challengesHeroPictures } from '@/utils/challenges/challengePictures';

// The top About and the challenges pages share (19 Dec 2026)
describe('PageHero', () => {
  it('is the page’s one h1 with its kicker, swash, tagline and intro, then the prints and the postmarks', () => {
    const { container } = render(
      <PageHero
        name='test'
        headingId='t-title'
        kicker='Friends'
        title='Challenges'
        tagline='A tagline.'
        intro='The words under it.'
        introId='t-intro'
        pictures={challengesHeroPictures()}
        postmarks={<svg data-postmark='' />}
      />,
    );
    const header = container.querySelector('header[data-test-hero]');
    expect(header.querySelector('h1#t-title').textContent).toBe('Challenges');
    expect(header.textContent).toContain('Friends');
    expect(header.textContent).toContain('A tagline.');
    expect(container.querySelector('#t-intro').textContent).toBe('The words under it.');
    expect(header.querySelector('[data-gold-swash]')).toBeTruthy();
    const prints = header.querySelector('[data-test-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    // Four (the challenges pages', 20 Dec 2026, the user's wish: "i need a 4th image in the row"):
    // the outer two first, then the third, the second drawn last, so over the others
    const drawn = [...prints.querySelectorAll('[data-test-print]')].map((print) => print.getAttribute('data-test-print'));
    expect(drawn).toEqual(['mongol-rally-cars', 'jungle-zipline', 'mongol-rally-statue', 'cappadocia-balloons']);
    expect(prints.className).toContain('max-w-7xl');
    expect(prints.className).toContain('sm:aspect-[3/1]');
    // In a row from sm, each a little over a quarter of the row's width
    for (const print of prints.querySelectorAll('[data-test-print]')) expect(print.className).toContain('sm:w-[28%]');
    // On phones two rows of two, the bottom row the other way round (the same day, the user's
    // wish: "on small screens swap the bottom 2 images around"): the third on the right, the
    // fourth on the left, each back in the row from sm
    const third = prints.querySelector('[data-test-print="mongol-rally-statue"]').className.split(' ');
    const fourth = prints.querySelector('[data-test-print="jungle-zipline"]').className.split(' ');
    expect(third).toEqual(expect.arrayContaining(['right-0', 'sm:left-[48%]', 'sm:right-auto']));
    expect(fourth).toEqual(expect.arrayContaining(['left-[2%]', 'sm:left-auto', 'sm:right-[1%]']));
    expect(prints.querySelector('[data-postmark]')).toBeTruthy();
    // Never wider than the page: one column; a page's name never split mid-word, drawn small
    // enough for its widest word instead (20 Dec 2026, the user's report: "CHALLENGE / S")
    expect(header.className).toContain('grid-cols-[minmax(0,1fr)]');
    const h1 = header.querySelector('h1');
    expect(h1.className).not.toContain('break-words');
    expect(h1.className).toContain('text-[length:var(--hero-title-xs)]');
    expect(h1.style.getPropertyValue('--hero-title-xs')).toBe('min(3.25rem, calc((100vw - 6.5rem - 2px) / 8.05))');
  });

  it('lays out two prints as About’s', () => {
    const { container } = render(<PageHero name='test' headingId='t' kicker='Friends' title='Two' pictures={challengesHeroPictures().slice(0, 2)} />);
    const prints = container.querySelector('[data-test-prints]');
    expect(prints.querySelectorAll('[data-test-print]')).toHaveLength(2);
    expect(prints.className).toContain('max-w-5xl');
  });

  // Three (the challenges pages', 19 Dec 2026, until their fourth; the Pricing page's band)
  it('lays out three prints with the middle one over the other two', () => {
    const three = challengesHeroPictures().slice(0, 3);
    const { container } = render(<PageHero name='test' headingId='t' kicker='Friends' title='Three' pictures={three} />);
    const prints = container.querySelector('[data-test-prints]');
    expect([...prints.querySelectorAll('[data-test-print]')].map((print) => print.getAttribute('data-test-print'))).toEqual([three[0].key, three[2].key, three[1].key]);
    expect(prints.className).toContain('max-w-6xl');
    expect(prints.className).toContain('sm:aspect-[5/2]');
  });

  // A page may scatter its prints its own way (the country guides' index, 19 Dec 2026)
  it('takes a page’s own places for its prints and their box', () => {
    const places = ['left-[1%] place-one', 'left-[2%] place-two', 'left-[3%] place-three'];
    const { container } = render(
      <PageHero name='test' headingId='t' kicker='Friends' title='Three' pictures={challengesHeroPictures().slice(0, 3)} printPlaces={places} printsBox='aspect-[2/1] own-box' />,
    );
    const prints = container.querySelector('[data-test-prints]');
    expect(prints.className).toContain('own-box');
    expect(prints.className).not.toContain('sm:aspect-[5/2]');
    const shown = [...prints.querySelectorAll('[data-test-print]')];
    // Drawn left, right, then the middle one on top, each in its own place
    expect(shown.map((print) => print.className.match(/place-\w+/)?.[0])).toEqual(['place-one', 'place-three', 'place-two']);
  });

  it('has no prints without two pictures, nor a tagline or intro left out', () => {
    const { container } = render(<PageHero name='test' headingId='t' kicker='On now' title='A long title of my own' titleSize='medium' />);
    expect(container.querySelector('[data-test-prints]')).toBeNull();
    expect(container.querySelectorAll('p')).toHaveLength(1);
    // A name someone wrote: smaller, never under 1.5rem, past which a word too long for any phone wraps
    const h1 = container.querySelector('h1');
    expect(h1.style.getPropertyValue('--hero-title-xs')).toMatch(/^max\(1\.5rem, min\(2\.25rem, /);
    expect(h1.className).toContain('break-words');
  });

  it('keeps a long one-word name within a phone’s width, whole', () => {
    const { container } = render(<PageHero name='test' headingId='t' kicker='Friends' title='Challenges' titleSize='wide' />);
    const h1 = container.querySelector('h1');
    expect(h1.style.getPropertyValue('--hero-title-sm')).toBe('min(4.5rem, calc((100vw - 10.5rem - 2px) / 8.05))');
    expect(h1.style.getPropertyValue('--hero-title-xl')).toBe('min(6rem, calc((min(100vw - 1.5rem, 104rem) - 4rem) / 8.05))');
  });
});

describe('ButtonLink', () => {
  it('is a link in the main button’s look, named by its words, the arrow decoration', () => {
    const { container } = render(
      <MemoryRouter>
        <ButtonLink to='/vs'>Open Vs mode</ButtonLink>
      </MemoryRouter>,
    );
    const link = container.querySelector('a');
    expect(link.getAttribute('href')).toBe('/vs');
    expect(link.textContent).toBe('Open Vs mode');
    expect(link.className).toContain('btn-atlas');
    expect(link.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });
});
