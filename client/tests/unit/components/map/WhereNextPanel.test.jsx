import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import WhereNextPanel from '@/components/map/WhereNextPanel';
import useCountryGuides from '@/hooks/useCountryGuides';
import { withProviders } from './helpers';

vi.mock('@/hooks/useCountryGuides', () => ({ default: vi.fn() }));
vi.mock('@/utils/countries/countryPages', () => ({ COUNTRY_PAGES: [{ code: 'JP' }, { code: 'IS' }, { code: 'EG' }, { code: 'NO' }] }));
vi.mock('@/components/months/MonthLinks', () => ({ default: ({ months, lead }) => <p data-month-links={months.join(',')}>{lead}</p> }));

const months = (good) => Array.from({ length: 12 }, (_, m) => good[m] || 'avoid');
const GUIDES = [
  // November is month 10
  { code: 'JP', slug: 'japan', months: months({ 10: 'best', 3: 'best' }) },
  { code: 'IS', slug: 'iceland', months: months({ 5: 'best', 6: 'good' }) },
  { code: 'EG', slug: 'egypt', months: months({ 10: 'good' }) },
  { code: 'NO', slug: 'norway', months: months({}) },
];
const visits = (codes) => codes.map((countryCode) => ({ countryCode, status: 'WANT_TO_GO' }));
const open = (props) => {
  const onShowCountry = vi.fn();
  const result = render(withProviders(<WhereNextPanel onShowCountry={onShowCountry} onClose={() => {}} {...props} />));
  return { ...result, onShowCountry };
};

describe('WhereNextPanel', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date(2026, 10, 23, 12));
    useCountryGuides.mockReturnValue(GUIDES);
  });
  afterEach(() => vi.useRealTimers());

  // 27 Nov 2026, the user's wish: centred in the panel, and nicer than a line of text
  it('with nothing marked "Want to go", fills the panel with a passport page saying what to do', () => {
    useCountryGuides.mockReturnValue([]);
    const onOpenCountries = vi.fn();
    open({ visits: [{ countryCode: 'FR', status: 'VISITED' }], canEdit: true, onOpenCountries, passportHref: '/maps/m1/passport' });
    const page = screen.getByText('Where will you go?').closest('section');
    expect(page.querySelector('h3').textContent).toBe('Where will you go?');
    expect(page.textContent).toContain('Nothing is marked “Want to go” yet.');
    expect([...page.querySelectorAll('ol li')].map((li) => li.textContent)).toEqual([
      'Mark a country “Want to go”, on the map or in the country list.',
      'See the best month for each, from our country guides.',
      'Plan the trip, and count down the days.',
    ]);
    // The passport link on top, the page below, the two filling the panel
    expect(page.parentElement.className).toContain('grid-rows-[auto_minmax(0,1fr)]');
    expect(page.parentElement.parentElement.className).toContain('content-stretch');
    fireEvent.click(screen.getByText('Open the country list'));
    expect(onOpenCountries).toHaveBeenCalled();
  });

  it('tells someone who can’t edit only that nothing is marked yet', () => {
    useCountryGuides.mockReturnValue([]);
    open({ visits: [], onOpenCountries: vi.fn() });
    const page = screen.getByText('Where will you go?').closest('section');
    expect(page.textContent).toContain('Nothing on this map is marked “Want to go” yet.');
    expect(page.querySelector('ol')).toBeNull();
    expect(screen.queryByText('Open the country list')).toBeNull();
    expect(page.parentElement.className).toContain('grid-rows-[minmax(0,1fr)]');
  });

  it('waits for the guides it knows are coming', () => {
    useCountryGuides.mockReturnValue([]);
    open({ visits: visits(['JP']) });
    expect(screen.getByRole('status').textContent).toBe('Reading the country guides…');
  });

  it('lists what is good this month, then what comes up by month, then the rest', () => {
    const { container } = open({ visits: visits(['JP', 'IS', 'EG', 'NO', 'PE']) });
    expect(useCountryGuides).toHaveBeenCalledWith(['JP', 'IS', 'EG', 'NO', 'PE']);
    const now = container.querySelector('[aria-labelledby="where-next-now"]');
    expect(now.querySelector('h3').textContent).toBe('Good in November');
    const nowPlaces = [...now.querySelectorAll('[data-where-next]')].map((li) => li.getAttribute('data-where-next'));
    expect(nowPlaces).toEqual(['JP', 'EG']);
    expect(within(now.querySelector('[data-where-next="JP"]')).getByText('Best time')).toBeTruthy();
    expect(within(now.querySelector('[data-where-next="EG"]')).getByText('Good time')).toBeTruthy();
    const later = container.querySelector('[aria-labelledby="where-next-later"]');
    expect(later.querySelector('section').getAttribute('aria-label')).toBe('June');
    expect(later.querySelector('[data-where-next="IS"]')).not.toBeNull();
    expect(container.querySelector('[aria-labelledby="where-next-never"] [data-where-next="NO"]')).not.toBeNull();
    expect(container.querySelector('[aria-labelledby="where-next-no-guide"] [data-where-next="PE"]')).not.toBeNull();
    // This month, then the next beside it (15 Dec 2026, the user's wish)
    const links = container.querySelector('[data-month-links]');
    expect(links.getAttribute('data-month-links')).toBe('11,12');
    expect(links.textContent).toBe('More ideas for this month and next:');
  });

  it('gives December’s next month as January', () => {
    vi.setSystemTime(new Date(2026, 11, 15, 12));
    const { container } = open({ visits: visits(['JP']) });
    expect(container.querySelector('[data-month-links]').getAttribute('data-month-links')).toBe('12,1');
  });

  it('links each guide, and opens a place’s ticket on the map', () => {
    const { container, onShowCountry } = open({ visits: visits(['JP']) });
    const jp = container.querySelector('[data-where-next="JP"]');
    expect(jp.querySelector('a').getAttribute('href')).toBe('/countries/japan');
    expect(jp.textContent).toContain('Best: ');
    fireEvent.click(screen.getByText('Japan'));
    expect(onShowCountry).toHaveBeenCalledWith('JP');
  });

  // 24 Nov 2026, the user's wish; just "Passport" since 19 Dec 2026, the user's wish
  it('opens with "Passport", the list or not', () => {
    const { container, unmount } = open({ visits: visits(['JP']), passportHref: '/maps/m1/passport' });
    const link = container.querySelector('[data-passport-link]');
    expect(link.textContent).toBe('Passport');
    expect(link.getAttribute('href')).toBe('/maps/m1/passport');
    expect(container.querySelector('[data-map-panel] a')).toBe(link);
    unmount();
    useCountryGuides.mockReturnValue([]);
    const empty = open({ visits: [], passportHref: '/shared/ABCD-EFGH-JKMN/passport' });
    expect(empty.container.querySelector('[data-passport-link]').getAttribute('href')).toBe('/shared/ABCD-EFGH-JKMN/passport');
  });

  // 9 Dec 2026, the user's wish: the trips' way in, their toolbar stamp gone
  it('has "Plan a trip" beside "Passport", opening the trips', () => {
    const onOpenTrips = vi.fn();
    const { container } = open({ visits: visits(['JP']), passportHref: '/maps/m1/passport', canEdit: true, onOpenTrips });
    const row = container.querySelector('[data-where-next-actions]');
    expect(row.className).toContain('grid-cols-2');
    expect([...row.children].map((el) => el.textContent)).toEqual(['Passport', 'Plan a trip']);
    // Both a size smaller on a phone, as every map panel's button (19 Dec 2026, the user's wish)
    for (const control of row.children) expect(control.className).toContain('phone:[--btn-size:0.9375rem]');
    fireEvent.click(screen.getByRole('button', { name: 'Plan a trip' }));
    expect(onOpenTrips).toHaveBeenCalledTimes(1);
  });

  it('offers someone who can’t edit "See the trips" instead', () => {
    const onOpenTrips = vi.fn();
    open({ visits: visits(['JP']), onOpenTrips });
    expect(screen.queryByRole('button', { name: 'Plan a trip' })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'See the trips' }));
    expect(onOpenTrips).toHaveBeenCalledTimes(1);
  });

  it('keeps the button on top of the empty page, alone without a passport', () => {
    useCountryGuides.mockReturnValue([]);
    const { container } = open({ visits: [], canEdit: true, onOpenTrips: vi.fn() });
    const row = container.querySelector('[data-where-next-actions]');
    expect(row.className).not.toContain('grid-cols-2');
    expect(row.textContent).toBe('Plan a trip');
    const page = screen.getByText('Where will you go?').closest('section');
    expect(page.parentElement.className).toContain('grid-rows-[auto_minmax(0,1fr)]');
    expect(page.parentElement.firstElementChild).toBe(row);
  });

  it('has no passport link without one to go to', () => {
    const { container } = open({ visits: visits(['JP']) });
    expect(container.querySelector('[data-passport-link]')).toBeNull();
  });

  it('says when none is at its best this month', () => {
    open({ visits: visits(['IS']) });
    expect(screen.getByText('None of them is at its best this month.')).toBeTruthy();
  });
});
