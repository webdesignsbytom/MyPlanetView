// The continents on the travel pages (26 Dec 2026, the user's wish): their shapes drawn from the
// map, /travel's cards, and a continent page's top.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { CONTINENT_SHAPES } from '@/utils/countries/continentShapes.generated';
import { CONTINENT_SLUGS } from '@/utils/countries/continents';
import ContinentShape from '@/components/countries/ContinentShape';
import ContinentCards from '@/components/countries/ContinentCards';
import ContinentHero from '@/components/countries/ContinentHero';

const row = (slug, name, continentSlug, continent) => ({ slug, name, continentSlug, continent, path: `/travel/${continentSlug}/${slug}` });
const ROWS = [
  row('france', 'France', 'europe', 'Europe'),
  row('spain', 'Spain', 'europe', 'Europe'),
  row('japan', 'Japan', 'asia', 'Asia'),
  { ...row('antarctica', 'Antarctica', 'antarctica', 'Antarctica'), path: '/travel/antarctica' },
];

describe('the continents’ shapes', () => {
  it('has every continent, each a frame and its land, light enough to draw in the page', () => {
    expect(Object.keys(CONTINENT_SHAPES).sort()).toEqual(Object.values(CONTINENT_SLUGS).sort());
    for (const [slug, shape] of Object.entries(CONTINENT_SHAPES)) {
      const [, , width, height] = shape.viewBox.split(' ').map(Number);
      expect(width, slug).toBeGreaterThan(0);
      expect(height, slug).toBeGreaterThan(0);
      expect(shape.d, slug).toMatch(/^M-?[\d.]+ -?[\d.]+l/);
      expect(shape.edge, slug).toBeGreaterThan(0);
      // A few KB each: the map's own shapes are 700 KB
      expect(shape.d.length, slug).toBeLessThan(16 * 1024);
    }
  });

  it('draws a continent in its text colour, hidden from screen readers; nothing for one it has no shape for', () => {
    const { container } = render(<ContinentShape continent='europe' className='text-atlas-gold' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('viewBox')).toBe(CONTINENT_SHAPES.europe.viewBox);
    expect(svg.getAttribute('class')).toBe('text-atlas-gold');
    expect(svg.querySelector('path').getAttribute('fill')).toBe('currentColor');
    expect(render(<ContinentShape continent='atlantis' />).container.innerHTML).toBe('');
  });
});

describe('ContinentCards', () => {
  const show = (rows = ROWS) =>
    render(
      <MemoryRouter>
        <ContinentCards pages={rows} />
      </MemoryRouter>,
    );

  it('gives each continent with guides a card, A–Z: its shape, its name linking to its page, its guides counted', () => {
    const { container } = show();
    const cards = [...container.querySelectorAll('[data-continent-card]')];
    expect(cards.map((card) => card.getAttribute('data-continent-card'))).toEqual(['antarctica', 'asia', 'europe']);
    const europe = container.querySelector('[data-continent-card="europe"]');
    expect(europe.querySelector('a').getAttribute('href')).toBe('/travel/europe');
    expect(europe.querySelector('a').textContent).toBe('Europe');
    expect(europe.textContent).toContain('2 guides');
    expect(europe.querySelector('[data-continent-shape="europe"]')).toBeTruthy();
    // Antarctica's card opens its one guide, at the continent's own address
    expect(container.querySelector('[data-continent-card="antarctica"] a').getAttribute('href')).toBe('/travel/antarctica');
    expect(container.querySelector('[data-continent-card="antarctica"]').textContent).toContain('1 guide');
    expect(container.querySelector('h2').textContent).toBe('Choose a continent');
  });

  it('shows nothing without a guide', () => {
    expect(show([]).container.innerHTML).toBe('');
  });
});

describe('ContinentHero', () => {
  it('makes the continent’s name the page’s h1, its intro the description, its shape drawn large where the photos go', () => {
    const { container } = render(<ContinentHero continent='asia' name='Asia' count={48} />);
    expect(container.querySelector('h1#continent-title').textContent).toBe('Asia');
    expect(container.querySelector('#continent-subtitle').textContent).toMatch(/^48 country guides for Asia: when to go month by month/);
    expect(container.querySelector('[data-continent-hero-shape][data-continent-shape="asia"]')).toBeTruthy();
    expect(container.textContent).toContain('Where to go in Asia, and when to go.');
    expect(render(<ContinentHero continent='oceania' name='Oceania' count={1} />).container.querySelector('#continent-subtitle').textContent).toMatch(/^One country guide for Oceania/);
  });
});
