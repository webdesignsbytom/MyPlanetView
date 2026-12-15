import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CountryMapTrips from '@/components/countryMap/CountryMapTrips';

// The trips beside a country's own map (15 Dec 2026, the user's wish): each its first photo
// there and its title, opening the trip

const TRIPS = [
  { trip: { id: 't1', title: 'Vietnam 2012', startDate: '2012-02-04', endDate: '2012-02-22' }, cover: 'https://example.com/hanoi.webp' },
  { trip: { id: 't2', title: 'Vietnam 2015: the caves and the north' }, cover: null },
  { trip: { id: 'g1', title: 'A group trip', linked: true, canOpen: false }, cover: null },
];

const draw = (props) =>
  render(
    <MemoryRouter>
      <CountryMapTrips name='Vietnam' trips={TRIPS} {...props} />
    </MemoryRouter>,
  );

describe('CountryMapTrips', () => {
  it('names the place and lists each trip with its photo and title, opening its trip', () => {
    const { container, getByText } = draw();
    expect(getByText('Trips to Vietnam').tagName).toBe('H3');
    const rows = [...container.querySelectorAll('[data-country-map-trip]')];
    expect(rows.map((row) => row.getAttribute('data-country-map-trip'))).toEqual(['t1', 't2', 'g1']);
    // How many, beside the heading
    expect(container.querySelector('[data-trip-count]').textContent).toBe('3');
    const first = rows[0].querySelector('a');
    expect(first.getAttribute('href')).toBe('/trips/t1');
    expect(first.querySelector('[data-trip-title]').textContent).toBe('Vietnam 2012');
    // Its dates under its title; a trip with none has no line for them
    expect(first.querySelector('[data-trip-dates]').textContent).toBe('Feb 2012');
    expect(rows[1].querySelector('[data-trip-dates]')).toBeNull();
    expect(rows[0].querySelector('img[data-trip-cover]').getAttribute('src')).toBe('https://example.com/hanoi.webp');
    expect(rows[0].querySelector('img').getAttribute('alt')).toBe('');
    // No photo: a suitcase in its place, still a link
    expect(rows[1].querySelector('img')).toBeNull();
    expect(rows[1].querySelector('a').getAttribute('href')).toBe('/trips/t2');
    // A group trip the viewer isn't on can't be opened
    expect(rows[2].querySelector('a')).toBeNull();
    expect(rows[2].textContent).toBe('A group trip');
  });

  it('opens nothing through a share link', () => {
    const { container } = draw({ noLinks: true });
    expect(container.querySelectorAll('a')).toHaveLength(0);
    expect(container.querySelectorAll('[data-country-map-trip]')).toHaveLength(3);
  });

  it('says "Trip" for one, and shows nothing for none', () => {
    const { getByText } = draw({ trips: TRIPS.slice(0, 1) });
    expect(getByText('Trip to Vietnam')).toBeTruthy();
    const { container } = draw({ trips: [] });
    expect(container.querySelector('[data-country-map-trips]')).toBeNull();
  });

  // 15 Dec 2026, the user's wish: "it needs a close button in the top right"
  it('has a close stamp at the top right when it can be closed', () => {
    const onClose = vi.fn();
    const { container, getByRole } = draw({ onClose });
    const close = getByRole('button', { name: 'Close the trips to Vietnam' });
    // The last thing on the heading's row
    expect(close.parentElement.lastElementChild).toBe(close);
    expect(close.parentElement.querySelector('h3')).not.toBeNull();
    fireEvent.click(close);
    expect(onClose).toHaveBeenCalledTimes(1);
    const { container: without } = draw();
    expect(without.querySelector('button')).toBeNull();
    expect(container.querySelectorAll('button')).toHaveLength(1);
  });
});
