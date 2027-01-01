import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import WhereNextPanel from '@/components/map/WhereNextPanel';
import useCountryGuides from '@/hooks/useCountryGuides';
import { withProviders } from './helpers';

vi.mock('@/hooks/useCountryGuides', () => ({ default: vi.fn() }));
// The guides' own addresses (countryPagePath) as the real module has them
vi.mock('@/utils/countries/countryPages', async (importOriginal) => ({
  ...(await importOriginal()),
  COUNTRY_PAGES: [{ code: 'JP' }, { code: 'IS' }, { code: 'EG' }, { code: 'NO' }],
}));
vi.mock('@/components/months/MonthLinks', () => ({
  default: ({ months, lead, look, columns }) => (
    <p data-month-links={months.join(',')} data-look={look} data-columns={columns}>
      {lead}
    </p>
  ),
}));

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

  // 22 Dec 2026, the user's wish: a line of text made the panel small until the board came
  it('waits for the guides it knows are coming with the stamp loader filling the panel', () => {
    useCountryGuides.mockReturnValue([]);
    const { container } = open({ visits: visits(['JP']), passportHref: '/maps/m1/passport' });
    const loader = container.querySelector('[data-panel-busy]');
    expect(loader.getAttribute('role')).toBe('status');
    expect(loader.getAttribute('data-shape')).toBe('page');
    expect(loader.textContent).toContain('Opening where to go next…');
    // The passport link on top, the loader below, the two filling the panel; no board yet
    expect(loader.parentElement.className).toContain('grid-rows-[auto_minmax(0,1fr)]');
    expect(loader.parentElement.parentElement.className).toContain('content-stretch');
    expect(container.querySelector('[data-where-next-board]')).toBeNull();
  });

  // A row's name, its "When" box as seen and as heard, and its guide link
  const row = (el) => ({
    name: el.querySelector('button').textContent,
    when: el.querySelector('[data-where-next-when] [aria-hidden]').textContent,
    heard: el.querySelector('[data-where-next-when] .sr-only').textContent,
    tone: el.querySelector('[data-where-next-when]').getAttribute('data-where-next-when'),
    guide: el.querySelector('a')?.getAttribute('href') ?? null,
  });
  const part = (container, id) => container.querySelector(`[aria-labelledby="${id}"]`);
  const codesIn = (el) => [...el.querySelectorAll('[data-where-next]')].map((li) => li.getAttribute('data-where-next'));

  // 22 Dec 2026, the user's pick from the design lab: an airport departures board
  it('draws a departures board: boarding this month, later departures, any time, no timetable', () => {
    const { container } = open({ visits: visits(['JP', 'IS', 'EG', 'NO', 'PE']) });
    expect(useCountryGuides).toHaveBeenCalledWith(['JP', 'IS', 'EG', 'NO', 'PE']);
    const board = container.querySelector('[data-where-next-board]');
    // The heads, hidden from screen readers as each row says its own
    const heads = board.firstElementChild;
    expect(heads.getAttribute('aria-hidden')).toBe('true');
    expect(heads.textContent).toBe('DestinationWhen');
    expect([...board.querySelectorAll('h3')].map((h) => h.textContent)).toEqual(['Boarding in November', 'Later departures', 'Any time you can', 'No timetable yet']);

    const now = part(container, 'where-next-now');
    expect(codesIn(now)).toEqual(['JP', 'EG']);
    expect(row(now.querySelector('[data-where-next="JP"]'))).toEqual({ name: 'Japan', when: 'Best now', heard: 'Best time now', tone: 'best', guide: '/travel/asia/japan' });
    expect(row(now.querySelector('[data-where-next="EG"]'))).toEqual({ name: 'Egypt', when: 'Good now', heard: 'Good time now', tone: 'good', guide: '/travel/africa/egypt' });
    // In the guides' month colours
    expect(now.querySelector('[data-where-next="JP"] [data-where-next-when]').className).toContain('month-best');
    expect(now.querySelector('[data-where-next="EG"] [data-where-next-when]').className).toContain('month-good');

    const later = part(container, 'where-next-later');
    expect(row(later.querySelector('[data-where-next="IS"]'))).toEqual({ name: 'Iceland', when: 'Jun', heard: 'Best time in June', tone: 'best', guide: '/travel/europe/iceland' });
    expect(row(part(container, 'where-next-never').querySelector('[data-where-next="NO"]'))).toEqual({
      name: 'Norway',
      when: 'Any time',
      heard: 'Any time',
      tone: 'none',
      guide: '/travel/europe/norway',
    });
    // No guide, so no book stamp
    expect(row(part(container, 'where-next-no-guide').querySelector('[data-where-next="PE"]'))).toEqual({ name: 'Peru', when: 'Soon', heard: 'No guide yet', tone: 'none', guide: null });

    // This month, then the next beside it (15 Dec 2026, the user's wish), as two pills side by side
    const links = container.querySelector('[data-month-links]');
    expect(links.getAttribute('data-month-links')).toBe('11,12');
    expect(links.getAttribute('data-look')).toBe('pill');
    expect(links.getAttribute('data-columns')).toBe('grid-cols-2');
    expect(links.textContent).toBe('Where else to go in November and December:');
  });

  it('leaves out the parts with nobody in them', () => {
    const { container } = open({ visits: visits(['JP']) });
    expect(part(container, 'where-next-later')).toBeNull();
    expect(part(container, 'where-next-never')).toBeNull();
    expect(part(container, 'where-next-no-guide')).toBeNull();
  });

  it('gives December’s next month as January', () => {
    vi.setSystemTime(new Date(2026, 11, 15, 12));
    const { container } = open({ visits: visits(['JP']) });
    const links = container.querySelector('[data-month-links]');
    expect(links.getAttribute('data-month-links')).toBe('12,1');
    expect(links.textContent).toBe('Where else to go in December and January:');
  });

  it('links each guide by its book stamp, and opens a place’s ticket on the map', () => {
    const { container, onShowCountry } = open({ visits: visits(['JP']) });
    const guide = container.querySelector('[data-where-next="JP"] a');
    expect(guide.getAttribute('aria-label')).toBe('Read the guide to Japan');
    expect(guide.getAttribute('href')).toBe('/travel/asia/japan');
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

  it('keeps "Boarding" with a line when none is at its best this month', () => {
    open({ visits: visits(['IS']) });
    expect(screen.getByText('Boarding in November').tagName).toBe('H3');
    expect(screen.getByText('None of them is at its best this month.')).toBeTruthy();
  });
});
