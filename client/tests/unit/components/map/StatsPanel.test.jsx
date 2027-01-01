import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import StatsPanel from '@/components/map/StatsPanel';
import useLandmarks from '@/hooks/useLandmarks';
import { aboutKm, worldShare } from '@/utils/map/travelStatWords';
import { withProviders } from './helpers';
import { DistanceUnitProvider } from '@/hooks/useDistanceUnit';

vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));

const STATS = {
  countries: 12,
  countriesInWorld: 226,
  continents: 4,
  specialPlaces: 1,
  regions: 2,
  photos: 40,
  landmarks: 9,
  trips: 3,
  daysAway: 1200,
  distanceKm: 23456,
  furthest: { countryCode: 'NZ', km: 18000 },
  homeCountryCode: 'GB',
  byTraveller: [
    { travellerId: 't1', name: 'Charlie', countries: 10, daysAway: 1200 },
    { travellerId: 't2', name: 'Alex', countries: 1, daysAway: 1 },
  ],
};

// Time away in more detail (23 Nov 2026)
const TIME = {
  longestTrip: { tripId: 'trip-1', title: 'Italian summer', days: 15 },
  daysByYear: [
    { year: 2026, days: 2 },
    { year: 2025, days: 40 },
  ],
  daysByPlace: ['IT', 'FR', 'ES', 'PT', 'DE', 'NL', 'BE', 'JP'].map((countryCode, i) => ({ countryCode, days: 20 - i })),
};

const tiles = (container) =>
  Object.fromEntries([...container.querySelectorAll('dl > div')].map((tile) => [tile.querySelector('dt').textContent, [...tile.querySelectorAll('dd')].map((d) => d.textContent)]));

const open = (props = {}) => render(withProviders(<StatsPanel stats={STATS} onClose={() => {}} {...props} />));

describe('StatsPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useLandmarks.mockReturnValue({ landmarks: [] });
  });

  it('says so when there are no statistics', () => {
    open({ stats: null });
    expect(screen.getByText('No statistics yet.')).toBeTruthy();
  });

  it('shows every count, out of the most there can be', () => {
    const { container } = open();
    const t = tiles(container);
    expect(t.Countries).toEqual(['12']);
    expect(t['World coverage']).toEqual([worldShare(12, 226), '12 of 226 countries']);
    expect(t.Continents).toEqual(['4 of 7']);
    expect(t['Special places']).toEqual(['1 of 5']);
    expect(t.Regions[0]).toMatch(/^2 of \d+$/);
    expect(t.Photos).toEqual(['40']);
    expect(t.Landmarks).toEqual(['9']);
    expect(t['Days away']).toEqual(['1,200', '(completed trips)']);
    expect(t['Distance travelled']).toEqual([`${aboutKm(23456)} km`]);
    expect(t['Furthest from home'][0]).toBe('New Zealand');
    expect(t['Furthest from home'][1]).toBe(`About ${aboutKm(18000)} km from the United Kingdom`);
  });

  // 18 Dec 2026, the user's drawing: the world's share as a postmark, then the figures three to a
  // row with an icon each, gold lines between the rows, the distance travelled at the foot
  it('lays the figures out as drawn: the postmark, rows of three in order, the distance last', () => {
    useLandmarks.mockReturnValue({ landmarks: [{ id: 'a', isUnesco: true }] });
    const { container } = open({ stats: { ...STATS, ...TIME }, collected: { stamped: new Set(['a']), ticked: new Set() } });
    const block = container.querySelector('[data-stat-tiles]');
    // The postmark first, its arcs' words in its picture, hidden from screen readers
    const stamp = block.firstElementChild;
    expect(stamp.hasAttribute('data-world-coverage')).toBe(true);
    expect(stamp.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    expect(stamp.querySelector('svg').textContent).toContain('TRAVEL PASSPORT');
    expect(stamp.querySelector('svg').textContent).toContain('WORLD COVERAGE');
    expect(stamp.querySelector('dd').textContent).toBe(worldShare(12, 226));
    // Four wavy lines either side, the left ones the right ones turned over, each starting just
    // outside the ring (its outside edge 95.5 from its middle at 100, 100), never across it
    const waves = [...stamp.querySelectorAll('[data-stamp-waves]')];
    expect(waves).toHaveLength(2);
    expect(waves[0].getAttribute('transform')).toBeNull();
    expect(waves[1].getAttribute('transform')).toBe('translate(200 0) scale(-1 1)');
    for (const group of waves) {
      const starts = [...group.querySelectorAll('path')].map((path) => path.getAttribute('d').match(/^M ([\d.]+) ([\d.]+)/).slice(1).map(Number));
      expect(starts).toHaveLength(4);
      for (const [x, y] of starts) expect(Math.hypot(x - 100, y - 100)).toBeGreaterThan(95.5);
      for (const [x, y] of starts) expect(Math.hypot(x - 100, y - 100)).toBeLessThan(99);
    }

    // The rows: three, three, three, then the longest trip and the furthest place; each a list
    const rows = [...block.querySelectorAll(':scope > dl:not([data-stats-distance])')];
    const labels = rows.map((row) => [...row.querySelectorAll('dt')].map((dt) => dt.textContent));
    expect(labels).toEqual([
      ['Countries', 'Continents', 'Regions'],
      ['Special places', 'Photos', 'Landmarks'],
      ['Heritage sites', 'Trips', 'Days away'],
      ['Longest trip', 'Furthest from home'],
    ]);
    expect(rows.map((row) => row.className.split(' ').find((c) => c.startsWith('grid-cols-')))).toEqual(['grid-cols-3', 'grid-cols-3', 'grid-cols-3', 'grid-cols-2']);
    // Every figure has its icon, hidden from screen readers; a line before each but the first
    for (const row of rows) {
      const cells = [...row.querySelectorAll('[data-stat-tile]')];
      for (const cell of cells) expect(cell.querySelector('dt svg').getAttribute('aria-hidden')).toBe('true');
      expect(cells.map((cell) => cell.className.includes('before:w-px'))).toEqual(cells.map((_, i) => i > 0));
    }
    // A gold line between the rows, and one over the distance, which is last
    expect(block.querySelectorAll(':scope > [data-stats-rule]')).toHaveLength(rows.length);
    expect(block.lastElementChild.hasAttribute('data-stats-distance')).toBe(true);
    expect(block.lastElementChild.querySelector('dt').textContent).toBe('Distance travelled');
    // In Settings' width on wide screens
    expect(container.querySelector('[data-map-panel]').className).toContain('nophone:w-[37.5rem]');
  });

  // Until the landmarks have loaded, the server's count, and no World Heritage Sites
  it('leaves the World Heritage Sites out until the landmarks are known, the rest moving up', () => {
    const { container } = open({ stats: { ...STATS, ...TIME } });
    const rows = [...container.querySelectorAll('[data-stat-tiles] > dl:not([data-stats-distance])')];
    expect(rows.map((row) => [...row.querySelectorAll('dt')].map((dt) => dt.textContent))).toEqual([
      ['Countries', 'Continents', 'Regions'],
      ['Special places', 'Photos', 'Landmarks'],
      ['Trips', 'Days away', 'Longest trip'],
      ['Furthest from home'],
    ]);
  });

  // On a narrow phone a long figure breaks before its "of", never inside "of 1,366"
  it('keeps "of" and the most there can be together', () => {
    useLandmarks.mockReturnValue({ landmarks: [{ id: 'a', isUnesco: false }] });
    const { container } = open({ collected: { stamped: new Set(), ticked: new Set() } });
    const landmarks = [...container.querySelectorAll('[data-stat-tile]')].find((cell) => cell.querySelector('dt').textContent === 'Landmarks');
    const outOf = landmarks.querySelector('dd span');
    expect(outOf.textContent).toBe('of 1');
    expect(outOf.className).toContain('whitespace-nowrap');
  });

  // 15 Dec 2026, the user's wish: the distance travelled is the last tile
  it('puts the distance travelled last, with or without the furthest place', () => {
    const labels = (container) => [...container.querySelectorAll('[data-stat-tiles] dt')].map((dt) => dt.textContent);
    expect(labels(open({ stats: { ...STATS, ...TIME } }).container).at(-1)).toBe('Distance travelled');
    expect(labels(open({ stats: { ...STATS, furthest: null } }).container).at(-1)).toBe('Distance travelled');
  });

  it('leaves out the world share and the furthest place when it has none, and explains no distance', () => {
    const { container } = open({ stats: { ...STATS, countriesInWorld: 0, furthest: null, distanceKm: 0, daysAway: undefined, regions: undefined } });
    const t = tiles(container);
    expect(t['World coverage']).toBeUndefined();
    expect(container.querySelector('[data-world-coverage]')).toBeNull();
    expect(t['Furthest from home']).toBeUndefined();
    expect(t['Distance travelled']).toEqual(['0 km (home and back)']);
    expect(t['Days away'][0]).toBe('0');
    expect(t.Regions[0]).toMatch(/^0 of/);
  });

  // 24 Nov 2026, the user's wish: "Americans in miles always", and what the distance is like
  it('says what the distance travelled is like, and nothing for none', () => {
    const { container } = open();
    expect(container.querySelector('[data-distance-comparison]').textContent).toBe('23,500 km is further than every branch of the Great Wall of China.');
    // Centred under the tiles (15 Dec 2026, the user's wish)
    expect(container.querySelector('[data-distance-comparison]').className.split(' ')).toContain('text-center');
    const none = open({ stats: { ...STATS, distanceKm: 0 } });
    expect(none.container.querySelector('[data-distance-comparison]')).toBeNull();
  });

  // In the map's unit alone (15 Dec 2026, the user's wish: Settings chooses it)
  it('writes the distances in miles on a map shown in miles, never the kilometres too', () => {
    const { container } = render(
      withProviders(
        <DistanceUnitProvider value='miles'>
          <StatsPanel stats={STATS} onClose={() => {}} />
        </DistanceUnitProvider>,
      ),
    );
    const t = tiles(container);
    expect(t['Distance travelled']).toEqual(['14,600 miles']);
    expect(t['Furthest from home'][1]).toBe('About 11,200 miles from the United Kingdom');
    expect(container.querySelector('[data-distance-comparison]').textContent).toBe('14,600 miles is further than every branch of the Great Wall of China.');
  });

  it('counts the landmarks been to and the World Heritage Sites among them', () => {
    useLandmarks.mockReturnValue({
      landmarks: [
        { id: 'a', isUnesco: true },
        { id: 'b', isUnesco: false },
        { id: 'c', isUnesco: true },
      ],
    });
    const { container } = open({ collected: { stamped: new Set(['a']), ticked: new Set(['b']) } });
    expect(useLandmarks).toHaveBeenCalledWith(null, { enabled: true });
    const t = tiles(container);
    expect(t.Landmarks).toEqual(['2 of 3']);
    expect(t['Heritage sites']).toEqual(['1 of 2']);
  });

  it('offers each way on that it is given', () => {
    const calls = { onShareCard: vi.fn(), onPoster: vi.fn(), onMakeVideo: vi.fn(), onYearRecap: vi.fn(), onShowBadges: vi.fn(), onShowUnplaced: vi.fn() };
    const { container } = open({ ...calls, unplacedCount: 3, compareHref: '/compare?a=m1', vsHref: '/travel-showdown', passportHref: '/maps/m1/passport' });
    fireEvent.click(screen.getByText('Share a picture of my map'));
    fireEvent.click(screen.getByText('Map Poster'));
    fireEvent.click(screen.getByText('Make a video'));
    fireEvent.click(screen.getByText('Year of Travel'));
    fireEvent.click(screen.getByText('Badges & Goals'));
    fireEvent.click(screen.getByText('Unplaced (3)'));
    for (const fn of Object.values(calls)) expect(fn).toHaveBeenCalled();
    const links = [...container.querySelectorAll('a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Compare map', '/compare?a=m1'],
      ['VS mode', '/travel-showdown'],
      ['Passport', '/maps/m1/passport'],
    ]);
  });

  // 2 Jan 2027, the browser test run's finding 38: a visitor's card is of the owner's map
  it('names the owner’s map on the share button for a visitor', () => {
    const riley = open({ onShareCard: vi.fn(), whose: 'Riley' });
    expect(screen.getByText('Share a picture of Riley’s map')).toBeTruthy();
    riley.unmount();
    open({ onShareCard: vi.fn(), whose: '' });
    expect(screen.getByText('Share a picture of this map')).toBeTruthy();
    expect(screen.queryByText('Share a picture of my map')).toBeNull();
  });

  // 15 Dec 2026, the user's wish: every button but the share button two across
  it('puts the share button on its own and the rest two across, each filling its place', () => {
    const calls = { onShareCard: vi.fn(), onPoster: vi.fn(), onMakeVideo: vi.fn(), onFlightLog: vi.fn(), onYearRecap: vi.fn(), onShowBadges: vi.fn(), onShowUnplaced: vi.fn() };
    const { container } = open({ ...calls, unplacedCount: 4, compareHref: '/compare?a=m1', vsHref: '/travel-showdown', passportHref: '/maps/m1/passport' });
    const grid = container.querySelector('[data-stats-actions]');
    expect(grid.className.split(' ')).toContain('grid-cols-2');
    // 19 Dec 2026, the user's wish: the gap between the columns half the rows'
    expect(grid.className.split(' ')).toEqual(expect.arrayContaining(['gap-x-1.5', 'gap-y-3']));
    expect(grid.contains(screen.getByText('Share a picture of my map'))).toBe(false);
    const inGrid = ['Map Poster', 'Make a video', 'Flight log', 'Year of Travel', 'Unplaced (4)', 'Badges & Goals', 'Compare map', 'VS mode', 'Passport'];
    for (const words of inGrid) expect(grid.contains(screen.getByText(words))).toBe(true);
    // The unplaced photos' button isn't held to its words' width there
    expect(screen.getByText('Unplaced (4)').closest('button').parentElement.className).toBe('grid');
    // The links look as the buttons beside them
    const button = screen.getByText('Make a video').closest('button').className;
    expect(screen.getByText('Compare map').closest('a').className).toBe(button);
    // 19 Dec 2026, the user's wishes: every one's icon fixed at its left, the words beside it, the
    // lettering a size smaller on a phone, and a photo's icon for the unplaced photos
    for (const words of inGrid) {
      const control = screen.getByText(words).closest('button, a');
      expect(control.className).toContain('grid-cols-[1.25rem_minmax(0,1fr)]');
      expect(control.className).toContain('phone:[--btn-size:0.9375rem]');
      expect(control.firstElementChild.tagName.toLowerCase()).toBe('svg');
      expect(control.firstElementChild.getAttribute('aria-hidden')).toBe('true');
      expect(control.children[1].textContent).toBe(words);
    }
    // The share button above them keeps its words in the middle, a size smaller on a phone too, as
    // every map panel's button (19 Dec 2026, the user's wish)
    const share = screen.getByText('Share a picture of my map').closest('button').className;
    expect(share).toContain('justify-center');
    expect(share).toContain('phone:[--btn-size:0.9375rem]');
  });

  it('offers none of them through a share link', () => {
    const { container } = open();
    // The close stamp, and the collector's counts' "to go" list (not an action)
    const actions = [...container.querySelectorAll('[data-map-panel] button')].filter((b) => !b.closest('[data-collector-counts]'));
    expect(actions).toHaveLength(1);
    expect(container.querySelector('a')).toBeNull();
    expect(container.querySelector('[data-stats-actions]')).toBeNull();
  });

  it('lists each traveller’s countries and days away on a map with more than one', () => {
    open({ travellers: [{ id: 't1' }, { id: 't2' }] });
    expect(screen.getByText('Each traveller, from completed trips')).toBeTruthy();
    expect(screen.getByText('Charlie').nextSibling.textContent).toBe('10 countries · 1,200 days');
    expect(screen.getByText('Alex').nextSibling.textContent).toBe('1 country · 1 day');
    const { container } = open({ travellers: [{ id: 't1' }] });
    expect(container.textContent).not.toContain('Each traveller');
  });

  // 23 Nov 2026: the share of a life away, for editors with a date of birth
  it('adds each traveller’s share of their life away when the stats carry one', () => {
    const byTraveller = [
      { travellerId: 't1', name: 'Charlie', countries: 10, daysAway: 1200, lifeAwayShare: 9.4 },
      { travellerId: 't2', name: 'Alex', countries: 2, daysAway: 3, lifeAwayShare: 0 },
      { travellerId: 't3', name: 'Mia', countries: 0, daysAway: 0, lifeAwayShare: 0 },
      { travellerId: 't4', name: 'Jo', countries: 1, daysAway: 5, lifeAwayShare: null },
    ];
    open({ stats: { ...STATS, byTraveller }, travellers: byTraveller.map((t) => ({ id: t.travellerId })) });
    expect(screen.getByText('Charlie').nextSibling.textContent).toBe('10 countries · 1,200 days · 9.4% of their life');
    expect(screen.getByText('Alex').nextSibling.textContent).toBe('2 countries · 3 days · under 0.1% of their life');
    // Never away yet, or no date of birth: no share
    expect(screen.getByText('Mia').nextSibling.textContent).toBe('0 countries · 0 days');
    expect(screen.getByText('Jo').nextSibling.textContent).toBe('1 country · 5 days');
  });

  it('names the longest trip, and lists the days away each year and every country at once', () => {
    const { container } = open({ stats: { ...STATS, ...TIME } });
    expect(tiles(container)['Longest trip']).toEqual(['15 days', 'Italian summer']);

    const years = container.querySelector('[data-days-by-year]');
    expect(years.querySelector('h3').textContent).toBe('Days away each year');
    expect([...years.querySelectorAll('li')].map((li) => li.querySelector('span').textContent)).toEqual(['20262 days', '202540 days']);
    // The bars: the biggest the full width, a short stay still showing
    const bars = [...years.querySelectorAll('li [aria-hidden] span')].map((bar) => bar.style.width);
    expect(bars).toEqual(['5%', '100%']);

    // 15 Dec 2026, the user's wish: every country at once, no "Show all"
    const places = container.querySelector('[data-days-by-place]');
    const names = [...places.querySelectorAll('li')].map((li) => li.querySelector('span span').textContent);
    expect(names).toEqual(['Italy', 'France', 'Spain', 'Portugal', 'Germany', 'Netherlands', 'Belgium', 'Japan']);
    expect(container.textContent).not.toContain('Show all');
  });

  // 15 Dec 2026, the user's wish: each list folds under an arrow on the right of its heading
  it('folds each list of days away under its heading, kept for the visit', () => {
    sessionStorage.clear();
    const { container, unmount } = open({ stats: { ...STATS, ...TIME } });
    const years = container.querySelector('[data-days-by-year]');
    const places = container.querySelector('[data-days-by-place]');
    const toggle = (section) => section.querySelector('[data-fold-toggle]');
    const body = (section) => document.getElementById(toggle(section).getAttribute('aria-controls'));

    // Open to start with; the arrow is the heading's last part, after its name
    expect(toggle(years).getAttribute('aria-expanded')).toBe('true');
    expect(toggle(years).lastElementChild.tagName.toLowerCase()).toBe('svg');
    expect(body(years).hidden).toBe(false);
    // These keep their dashed rule (the goals' went, 15 Dec 2026, the user's wish)
    expect(years.querySelector('h3').className).toContain('border-dashed');

    fireEvent.click(toggle(years));
    expect(toggle(years).getAttribute('aria-expanded')).toBe('false');
    expect(body(years).hidden).toBe(true);
    // The other list stays open
    expect(body(places).hidden).toBe(false);

    // Opened again in the same visit, it's still folded
    unmount();
    const again = open({ stats: { ...STATS, ...TIME } });
    const yearsAgain = again.container.querySelector('[data-days-by-year]');
    expect(toggle(yearsAgain).getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(toggle(yearsAgain));
    expect(toggle(yearsAgain).getAttribute('aria-expanded')).toBe('true');
    expect(sessionStorage.getItem('mpv:daysByYearClosed')).toBeNull();
  });

  // Collector's counts (24 Nov 2026, the user's wish): a counter beside the map's own
  it('counts the UN member states been to, the ones to go opening their countries', () => {
    const onOpenCountry = vi.fn();
    const visits = [
      { countryCode: 'FR', status: 'VISITED' },
      { countryCode: 'GL', status: 'VISITED' },
    ];
    const { container } = open({ stats: { ...STATS, unCountries: 1 }, visits, onOpenCountry });
    const counts = container.querySelector('[data-collector-counts]');
    expect(counts.textContent).toContain('1 of 193');
    fireEvent.click(screen.getByText('Show the 192 to go'));
    fireEvent.click(counts.querySelector('[data-un-to-go="DE"] button'));
    expect(onOpenCountry).toHaveBeenCalledWith('DE');
  });

  it('shows none of the time away when no trip has dates', () => {
    const { container } = open({ stats: { ...STATS, longestTrip: null, daysByYear: [], daysByPlace: [] } });
    expect(tiles(container)['Longest trip']).toBeUndefined();
    expect(container.querySelector('[data-days-by-year]')).toBeNull();
    expect(container.querySelector('[data-days-by-place]')).toBeNull();
  });
});
