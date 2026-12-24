// A country's own page of the scrapbook as a card, ahead of its landmarks' cards
// (src/components/scrapbook/ScrapbookCountryCard.jsx; 24 Dec 2026, the user's wish: "we need a
// special one for country").
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import ScrapbookCountryCard from '@/components/scrapbook/ScrapbookCountryCard';
import { posterUrl, postersFor } from '@/utils/map/posterData';

const sights = (n) => Array.from({ length: n }, (_, i) => ({ kind: 'sight', id: `lm-${i}`, landmarkId: `lm-${i}`, name: `Sight ${i}`, countryCode: 'FR' }));
const countryPage = (extra = {}) => ({
  kind: 'country',
  id: 'country:FR',
  name: 'France',
  countryCode: 'FR',
  enteredOn: '2019-04-10',
  status: 'VISITED',
  sights: sights(11),
  ...extra,
});
const card = () => document.querySelector('[data-scrapbook-card]');

describe('ScrapbookCountryCard', () => {
  it('is a button marked with its page and country', () => {
    render(<ScrapbookCountryCard page={countryPage()} onOpen={() => {}} />);
    expect(card().tagName).toBe('BUTTON');
    expect(card().getAttribute('type')).toBe('button');
    expect(card().getAttribute('data-scrapbook-card')).toBe('country:FR');
    expect(card().getAttribute('data-scrapbook-country')).toBe('FR');
    expect(card().style.getPropertyValue('--turn')).toMatch(/^-?\d+\.\d{2}deg$/);
  });

  it('says “Postcards from”, the country’s name, its first visit and how many landmarks were seen', () => {
    render(<ScrapbookCountryCard page={countryPage()} onOpen={() => {}} />);
    expect(screen.getByText('Postcards from')).toBeTruthy();
    expect(card().querySelector('.scrap-country-card-name').textContent).toBe('France');
    expect(screen.getByText('First visit · 10 Apr 2019')).toBeTruthy();
    expect(screen.getByText('11 landmarks seen')).toBeTruthy();
  });

  it('reads a first visit given as a timestamp by its day', () => {
    render(<ScrapbookCountryCard page={countryPage({ enteredOn: '2016-08-01T00:00:00.000Z' })} onOpen={() => {}} />);
    expect(screen.getByText('First visit · 1 Aug 2016')).toBeTruthy();
  });

  it('says one landmark in the singular, and none yet when there are none', () => {
    const { unmount } = render(<ScrapbookCountryCard page={countryPage({ sights: sights(1) })} onOpen={() => {}} />);
    expect(screen.getByText('1 landmark seen')).toBeTruthy();
    unmount();
    render(<ScrapbookCountryCard page={countryPage({ sights: [] })} onOpen={() => {}} />);
    expect(screen.getByText('No landmarks seen yet')).toBeTruthy();
  });

  it('leaves out the first visit when it has no date', () => {
    render(<ScrapbookCountryCard page={countryPage({ enteredOn: null })} onOpen={() => {}} />);
    expect(card().textContent).not.toContain('First visit');
    expect(card().querySelector('.scrap-card-meta')).toBeNull();
  });

  it('tapes on the country’s travel poster, kept from screen readers', () => {
    const poster = postersFor('FR')[0];
    render(<ScrapbookCountryCard page={countryPage()} onOpen={() => {}} />);
    const img = card().querySelector('[data-country-card-poster]');
    expect(img.getAttribute('data-country-card-poster')).toBe(poster.name);
    expect(img.getAttribute('src')).toBe(posterUrl(poster.name, 'webp'));
    expect(img.getAttribute('alt')).toBe('');
    expect(card().querySelector('source').getAttribute('srcset')).toBe(posterUrl(poster.name, 'avif'));
    expect(img.closest('[aria-hidden="true"]')).toBeTruthy();
    expect(card().querySelector('.scrap-country-card-poster .scrap-tape')).toBeTruthy();
    expect(card().querySelector('.scrap-country-card-blank')).toBeNull();
  });

  it('draws a blank in its place where the country has no poster', () => {
    // Every place on the map has a poster today, so a code with none stands in
    expect(postersFor('ZZ')).toEqual([]);
    render(<ScrapbookCountryCard page={countryPage({ id: 'country:ZZ', name: 'Nowhere', countryCode: 'ZZ' })} onOpen={() => {}} />);
    expect(card().querySelector('img')).toBeNull();
    expect(card().querySelector('.scrap-country-card-blank [data-doodle="mountains"]')).toBeTruthy();
    expect(card().querySelector('.scrap-country-card-name').textContent).toBe('Nowhere');
  });

  it('opens its page when pressed', () => {
    const onOpen = vi.fn();
    render(<ScrapbookCountryCard page={countryPage()} onOpen={onOpen} />);
    fireEvent.click(card());
    expect(onOpen).toHaveBeenCalledTimes(1);
    expect(onOpen).toHaveBeenCalledWith('country:FR');
  });

  it('sits at the same tilt every visit', () => {
    const first = render(<ScrapbookCountryCard page={countryPage()} onOpen={() => {}} />);
    const turns = [card().style.getPropertyValue('--turn'), card().querySelector('.scrap-country-card-poster').style.getPropertyValue('--turn')];
    first.unmount();
    render(<ScrapbookCountryCard page={countryPage()} onOpen={() => {}} />);
    expect([card().style.getPropertyValue('--turn'), card().querySelector('.scrap-country-card-poster').style.getPropertyValue('--turn')]).toEqual(turns);
  });
});
