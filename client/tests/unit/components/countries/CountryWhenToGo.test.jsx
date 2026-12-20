import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { render, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CountryWhenToGo from '@/components/countries/CountryWhenToGo';
import { RATING_MEANINGS } from '@/utils/countries/countryContent';

// The published month pages: April and July (MonthLinks shows only the guide's best months among them)
vi.mock('@/utils/months/monthPages', () => ({
  CHECKED_MONTH_PAGES: [
    { month: 4, slug: 'april', status: 'checked' },
    { month: 7, slug: 'july', status: 'checked' },
  ],
}));

const MONTHS = ['good', 'good', 'good', 'best', 'best', 'best', 'avoid', 'avoid', 'best', 'best', 'good', 'good'];

const festivalPhoto = { width: 640, height: 360, author: 'A. Snapper', licence: 'CC BY 4.0', licenceUrl: 'https://creativecommons.org/licenses/by/4.0', file: 'Bastille Day.jpg' };

const whenToGo = (overrides = {}) => ({
  stripLabel: 'For Paris and the north.',
  months: MONTHS,
  seasons: [
    { name: 'Spring', months: [3, 4, 5], text: 'Mild and green.' },
    { name: 'Winter', months: [12, 1, 2], text: 'Cold and grey.' },
  ],
  weather: 'Mild in the north, hot in the south.',
  festivals: [
    { name: 'Bastille Day', key: 'bastille-day', when: '14 July', place: 'Everywhere', months: [7], text: 'Fireworks.', photo: festivalPhoto },
    { name: 'Fête de la Musique', key: 'fete', when: '21 June', text: 'Music in the streets.' },
  ],
  regions: [
    { name: 'The south', months: ['good', 'good', 'good', 'best', 'best', 'avoid', 'avoid', 'avoid', 'best', 'best', 'good', 'good'], text: 'Hotter.' },
    { name: 'The Alps', text: 'Ski in winter.' },
  ],
  ...overrides,
});

const show = (overrides) =>
  render(
    <MemoryRouter>
      <CountryWhenToGo name='France' whenToGo={whenToGo(overrides)} />
    </MemoryRouter>,
  );

describe('CountryWhenToGo', () => {
  it('shows the strip’s label and the month strip, named for the country', () => {
    const { container } = show();
    expect(container.querySelector('#country-when-heading').textContent).toBe('When to go');
    expect(within(container).getByText('For Paris and the north.')).toBeTruthy();
    const strip = container.querySelector('ol[aria-label="France, month by month"]');
    expect(strip.querySelectorAll('li').length).toBe(12);
  });

  it('explains every rating in words', () => {
    const { container } = show();
    const legend = container.querySelector('dl');
    expect([...legend.querySelectorAll('dt')].map((dt) => dt.textContent)).toEqual(['Best', 'Good', 'Avoid']);
    expect([...legend.querySelectorAll('dd')].map((dd) => dd.textContent)).toEqual([
      RATING_MEANINGS.best,
      RATING_MEANINGS.good,
      RATING_MEANINGS.avoid,
    ]);
  });

  it('links the published month pages of its best months only', () => {
    const { container } = show();
    const nav = container.querySelector('nav[aria-label="Where to go, month by month"]');
    expect(within(nav).getByText('Where else is at its best in France’s best months:')).toBeTruthy();
    expect([...nav.querySelectorAll('a')].map((a) => [a.textContent, a.getAttribute('href')])).toEqual([['April', '/where-to-go/april']]);
  });

  it('leaves the strip’s label out when there is none', () => {
    const { container } = show({ stripLabel: '' });
    expect(within(container).queryByText('For Paris and the north.')).toBeNull();
  });

  it('gives each season its months in words', () => {
    const { container } = show();
    const seasons = container.querySelectorAll('[aria-labelledby="country-seasons-heading"] li');
    expect(seasons[0].textContent).toContain('Spring (March to May)');
    expect(seasons[0].textContent).toContain('Mild and green.');
    expect(seasons[1].textContent).toContain('Winter (December to February)');
  });

  it('says the weather, and lists the festivals with when and where, a photo where there is one', () => {
    const { container } = show();
    expect(container.querySelector('[aria-labelledby="country-weather-heading"] p').textContent).toBe('Mild in the north, hot in the south.');
    const festivals = container.querySelectorAll('[aria-labelledby="country-festivals-heading"] li');
    expect(festivals[0].textContent).toContain('14 July · Everywhere');
    expect(festivals[0].querySelector('img').getAttribute('src')).toMatch(/festivalPhotos\/bastille-day-640\.webp$/);
    expect(within(festivals[0]).getByText('A. Snapper')).toBeTruthy();
    expect(festivals[1].textContent).toContain('21 June');
    expect(festivals[1].textContent).not.toContain('·');
    expect(festivals[1].querySelector('figure')).toBeNull();
  });

  // 19 Dec 2026, the guides' new look: the photo a deckle-edged print, the months on a ribbon
  it('gives a festival its months on a burgundy ribbon, hidden from screen readers, and its photo as a print', () => {
    const { container } = show({
      festivals: [
        { name: 'Bastille Day', key: 'bastille-day', when: '14 July', months: [7], text: 'Fireworks.', photo: festivalPhoto },
        { name: 'Equinox', key: 'equinox', when: 'March and September', months: [3, 9], text: 'Sunrise.' },
        { name: 'Fête de la Musique', key: 'fete', when: '21 June', text: 'Music in the streets.' },
      ],
    });
    const festivals = container.querySelectorAll('[aria-labelledby="country-festivals-heading"] li');
    const ribbon = festivals[0].querySelector('.guide-ribbon');
    expect(ribbon.getAttribute('aria-hidden')).toBe('true');
    expect(ribbon.textContent).toBe('Jul');
    expect(festivals[1].querySelector('.guide-ribbon').textContent).toBe('Mar · Sep');
    expect(festivals[2].querySelector('.guide-ribbon')).toBeNull();
    expect(festivals[0].querySelector('figure .deckle-print img')).toBeTruthy();
  });

  it('puts the months, their key and the month pages on a card', () => {
    const { container } = show();
    const card = container.querySelector('[data-guide-months]');
    expect(card.className).toContain('guide-card');
    expect(card.querySelector('ol[aria-label="France, month by month"]')).toBeTruthy();
    expect(card.querySelector('dl')).toBeTruthy();
    expect(card.querySelector('nav[aria-label="Where to go, month by month"]')).toBeTruthy();
  });

  // 19 Dec 2026, the user's wishes: "more clearly laid out", and no green
  it('heads the card "Month by month" with what the strip covers, keys each rating with a tile as the strip draws it, and links the months as pills', () => {
    const { container } = show();
    const card = container.querySelector('[data-guide-months]');
    expect(card.tagName).toBe('SECTION');
    expect(card.getAttribute('aria-labelledby')).toBe('country-months-heading');
    const head = card.querySelector('[data-guide-months-head]');
    expect(head.querySelector('h3').textContent).toBe('Month by month');
    expect(head.textContent).toContain('For Paris and the north.');
    const tiles = [...card.querySelectorAll('[data-month-key] [data-key-tile]')];
    expect(tiles.map((tile) => tile.getAttribute('data-key-tile'))).toEqual(['best', 'good', 'avoid']);
    expect(tiles.map((tile) => tile.className.match(/month-\w+/)[0])).toEqual(['month-best', 'month-good', 'month-avoid']);
    for (const tile of tiles) expect(tile.getAttribute('aria-hidden')).toBe('true');
    // Each rating in a dashed box of its own; the strip's note the card's width on a phone, beside
    // the ring from sm (20 Dec 2026, the user's wish)
    const ratings = [...card.querySelectorAll('[data-month-key-rating]')];
    expect(ratings.map((box) => box.getAttribute('data-month-key-rating'))).toEqual(['best', 'good', 'avoid']);
    for (const box of ratings) expect(box.className).toContain('guide-key-box');
    const note = [...head.querySelectorAll('p')].find((p) => p.textContent.includes('For Paris and the north.'));
    expect(note.className.split(/\s+/)).toEqual(expect.arrayContaining(['col-span-2', 'sm:col-span-1', 'sm:col-start-2']));
    const link = card.querySelector('a[data-month-link="4"]');
    expect(link.className).toContain('rounded-full');
    expect(link.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  });

  it('puts each subsection after the card under a line of its own, and a region’s strip in the colours that show on the ground', () => {
    const { container } = show();
    for (const id of ['seasons', 'weather', 'festivals', 'regions']) {
      expect(container.querySelector(`[aria-labelledby="country-${id}-heading"]`).className).toContain('guide-subsection');
    }
    const strip = container.querySelector('[aria-labelledby="country-regions-heading"] ol');
    expect(strip.parentElement.className).toContain('atlas-tokens-cream');
    expect(strip.parentElement.className).toContain('dark:atlas-tokens-navy');
  });

  it('shows how the regions differ, with a strip in words where a region has its months', () => {
    const { container } = show();
    const regions = container.querySelectorAll('[aria-labelledby="country-regions-heading"] > ul > li');
    expect(regions.length).toBe(2);
    expect(regions[0].querySelector('ol').getAttribute('aria-hidden')).toBe('true');
    expect(regions[0].textContent).toContain('Best: Apr–May, Sep–Oct');
    expect(regions[0].textContent).toContain('Avoid: Jun–Aug');
    expect(regions[1].querySelector('ol')).toBeNull();
    expect(regions[1].textContent).toContain('Ski in winter.');
  });

  it('has no regions section when the content gives none', () => {
    const { container } = show({ regions: undefined });
    expect(container.querySelector('#country-regions-heading')).toBeNull();
  });
});
