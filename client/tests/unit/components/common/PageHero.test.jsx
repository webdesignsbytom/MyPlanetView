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
    // Three (the challenges pages', 19 Dec 2026): the middle one drawn last, so over the others
    const drawn = [...prints.querySelectorAll('[data-test-print]')].map((print) => print.getAttribute('data-test-print'));
    expect(drawn).toEqual(['great-wall-of-china-badaling', 'uluru-kata-tjuta-national-park', 'okavango-delta']);
    expect(prints.className).toContain('max-w-6xl');
    expect(prints.querySelector('[data-postmark]')).toBeTruthy();
    // Never wider than the page: one column, a long word wrapped
    expect(header.className).toContain('grid-cols-[minmax(0,1fr)]');
    expect(header.querySelector('h1').className).toContain('break-words');
  });

  it('lays out two prints as About’s', () => {
    const { container } = render(<PageHero name='test' headingId='t' kicker='Friends' title='Two' pictures={challengesHeroPictures().slice(0, 2)} />);
    const prints = container.querySelector('[data-test-prints]');
    expect(prints.querySelectorAll('[data-test-print]')).toHaveLength(2);
    expect(prints.className).toContain('max-w-5xl');
  });

  // A page may scatter its prints its own way (the country guides' index, 19 Dec 2026)
  it('takes a page’s own places for its prints and their box', () => {
    const places = ['left-[1%] place-one', 'left-[2%] place-two', 'left-[3%] place-three'];
    const { container } = render(
      <PageHero name='test' headingId='t' kicker='Friends' title='Three' pictures={challengesHeroPictures()} printPlaces={places} printsBox='aspect-[2/1] own-box' />,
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
    expect(container.querySelector('h1').className).toContain('text-4xl');
  });

  it('keeps a long one-word name within a phone’s width', () => {
    const { container } = render(<PageHero name='test' headingId='t' kicker='Friends' title='Challenges' titleSize='wide' />);
    expect(container.querySelector('h1').className).toContain('text-[min(3.25rem,11vw)]');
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
