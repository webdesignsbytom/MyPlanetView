// Our advert for trips drawn as a trip itself, filling any box (31 Dec 2026, the user’s wish: each
// set of adverts in its own look): src/components/plans/HouseTripFill.jsx and its map, HouseTripMap.jsx
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import HouseTripFill from '@/components/plans/HouseTripFill';
import HouseCardTile from '@/components/plans/HouseCardTile';
import { AuthContext } from '@/auth/AuthContext';
import { trackHouseCardChosen } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, HOUSE_FILL_CARDS } from '@/utils/plans/houseCards';
import { TRIP_DROPS } from '@/utils/plans/houseTrip';

vi.mock('@/utils/analytics/siteActions', () => ({ trackHouseCardChosen: vi.fn(), trackHouseCardShown: vi.fn() }));
// The map, with every country’s outline, stands in as a mark of what it was given (the real one is tested below)
vi.mock('@/components/plans/HouseTripMap', () => ({
  default: ({ width, height, area }) => <svg data-house-trip-map='' data-size={`${width}x${height}`} data-area={area ? `${area.x},${area.y},${area.w},${area.h}` : ''} />,
}));
// HouseCardTile’s shop cards: no catalogue and no sample picture asked for
vi.mock('@/hooks/useShopCatalogue', () => ({ default: () => ({ catalogue: null }), catalogueProduct: () => null }));
vi.mock('@/hooks/useShopSample', () => ({ default: () => null }));

const TRIPS = {
  cardKey: 'trips',
  to: '/maps/demo/trips',
  label: 'From My Planet View: Plan your next trip.',
  hook: HOUSE_CARDS.trips.hook,
  info: HOUSE_CARDS.trips.info,
  cta: HOUSE_CARDS.trips.cta,
  ...HOUSE_CARDS.trips.tripPlan,
};

// jsdom lays nothing out: the box is given its size, the button, tag and open part theirs (the open
// part half the box, the tag 200 × 50 in its top corner), and what overflows is said by the test.
// A route’s place or days is 20 wide in a column 60 wide, or 500 when it’s `routeCramped`.
function measure({ width, height, overflowing = () => false, area = null, tag = { width: 200, height: 50 }, button = 120, routeCramped = false }) {
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function rect() {
    let size = { width, height };
    if (this.hasAttribute('data-fill-cta')) size = { width: button, height: 40 };
    else if (this.hasAttribute('data-house-trip-tag')) size = tag;
    else if (this.hasAttribute('data-fill-picture')) size = area ?? { width, height: Math.round(height / 2) };
    else if (this.parentElement?.hasAttribute('data-house-trip-point')) size = { width: routeCramped ? 500 : 20, height: 10 };
    return { ...size, top: 0, left: 0, right: size.width, bottom: size.height, x: 0, y: 0 };
  });
  vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockImplementation(function scrollHeight() {
    return overflowing(this) ? 999 : 0;
  });
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockImplementation(function clientWidth() {
    if (this.hasAttribute('data-house-trip-card')) return width;
    if (this.hasAttribute('data-house-trip-point')) return 60;
    return 0;
  });
}

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <HouseTripFill {...TRIPS} {...props} />
    </MemoryRouter>,
  );
const ad = (container) => container.querySelector('a[data-house-card="trips"]');
const cardOf = (container) => container.querySelector('[data-house-trip-card]');

beforeEach(() => {
  vi.clearAllMocks();
});
afterEach(() => {
  vi.restoreAllMocks();
});

describe('HouseTripFill', () => {
  it('fills a tall box as a column: the map’s open part with the countdown’s tag over the trip’s navy card, every part of it', async () => {
    measure({ width: 560, height: 760 });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    const link = ad(container);
    expect(link.getAttribute('href')).toBe('/maps/demo/trips');
    expect(link.getAttribute('aria-label')).toBe(TRIPS.label);
    expect(link.getAttribute('data-house-look')).toBe('trip');
    expect(link.className).toContain('size-full');
    // Its own navy in light and dark mode, on any page
    expect(link.className).toContain('atlas-tokens-navy');
    expect(link.hasAttribute('data-keep-navy')).toBe(true);
    expect(link.getAttribute('data-fill-level')).toBe('0');
    // The open part first, the tag in it: the map’s countdown, and that it’s an example
    const area = link.querySelector('[data-fill-picture]');
    expect(link.children[1]).toBe(area);
    expect(area.querySelector('[data-house-trip-countdown]').textContent).toBe('12 days until Japan In Spring');
    expect(area.querySelector('[data-house-trip-example]').textContent).toBe('Example trip · 1–14 Apr');
    // The card: the kicker, the hook, the gold swash, what it is, the planner’s route and the button
    const card = cardOf(container);
    expect(card.className).toContain('atlas-card');
    expect(card.querySelector('[data-fill-kicker]').textContent).toBe('My Planet View · Trips');
    expect(card.querySelector('[data-fill-hook]').textContent).toBe('Plan your next trip');
    expect(card.querySelector('[data-gold-swash]')).not.toBeNull();
    expect(card.querySelector('[data-fill-info]').textContent).toBe(TRIPS.info);
    const points = [...card.querySelectorAll('[data-house-trip-point]')];
    expect(points.map((point) => point.querySelector('[data-house-trip-place]').textContent)).toEqual(['Home', 'Tokyo', 'Kyoto', 'Hiroshima', 'Home again']);
    expect(points.map((point) => point.getAttribute('data-house-trip-point'))).toEqual(['home', '1', '2', '3', 'home']);
    expect(points[1].querySelector('[data-house-trip-days]').textContent).toBe('1–5 Apr');
    const cta = card.querySelector('[data-fill-cta]');
    expect(cta.className).toContain('btn-atlas');
    expect(cta.textContent).toBe('Plan a trip');
    expect(cta.querySelector('svg')).not.toBeNull();
  });

  it('gives the map the open part under the tag, for the stops to stand in its middle', async () => {
    measure({ width: 560, height: 760, area: { width: 536, height: 400 } });
    const { container } = show();
    await waitFor(() => expect(container.querySelector('[data-house-trip-map]')).not.toBeNull());
    const map = container.querySelector('[data-house-trip-map]');
    expect(map.getAttribute('data-size')).toBe('560x760');
    // Under the 50-tall tag and its 4px gap, the rest of the open part
    expect(map.getAttribute('data-area')).toBe('0,54,536,346');
    // Behind everything, to the box’s edges, on the map’s sea until its land is in
    const ground = container.querySelector('[data-house-trip-ground]');
    expect(ground.className).toContain('absolute inset-0');
    expect(ground.className).toContain('bg-map-sea');
    expect(ground.contains(map)).toBe(true);
  });

  it('fills a wide box as a row, the card left of the map; a strip with the map first, and no route', async () => {
    measure({ width: 980, height: 560 });
    const row = show();
    await waitFor(() => expect(ad(row.container).getAttribute('data-fill-layout')).toBe('row'));
    const link = ad(row.container);
    expect(link.children[1]).toBe(cardOf(row.container));
    expect(link.children[2].hasAttribute('data-fill-picture')).toBe(true);
    // The card as tall as its words, on the map, never the box's full height; the wider part, for the route
    expect(cardOf(row.container).className).toContain('self-center');
    expect(cardOf(row.container).className).toContain('max-h-full');
    expect(link.style.gridTemplateColumns).toMatch(/^minmax\(0px?, 1\.2fr\) minmax\(\d+px, 0\.8fr\)$/);
    expect(row.container.querySelector('[data-house-trip-route]')).not.toBeNull();
    row.unmount();

    vi.restoreAllMocks();
    measure({ width: 860, height: 300 });
    const strip = show();
    await waitFor(() => expect(ad(strip.container).getAttribute('data-fill-layout')).toBe('strip'));
    expect(ad(strip.container).children[1].hasAttribute('data-fill-picture')).toBe(true);
    expect(strip.container.querySelector('[data-house-trip-route]')).toBeNull();
    expect(strip.container.querySelector('[data-house-trip-tag]')).not.toBeNull();
  });

  it('fills a list item as a slim one: the map’s stops in a stub, the words, the countdown’s tag and the button in the card', async () => {
    measure({ width: 1198, height: 90, area: { width: 193, height: 80 } });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('slim'));
    const card = cardOf(container);
    expect(card.querySelector('[data-house-trip-tag]')).not.toBeNull();
    expect(container.querySelector('[data-fill-picture] [data-house-trip-tag]')).toBeNull();
    expect(card.querySelector('[data-house-trip-route]')).toBeNull();
    expect(card.querySelector('[data-gold-swash]')).toBeNull();
    expect(card.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves parts out, least needed first, while the words don’t fit, and keeps the rest', async () => {
    // Too long while the kicker shows
    measure({ width: 560, height: 760, overflowing: (el) => el.hasAttribute('data-house-trip-card') && Boolean(el.querySelector('[data-fill-kicker]')) });
    const { container } = show();
    await waitFor(() => expect(ad(container).getAttribute('data-fill-level')).toBe('2'));
    const card = cardOf(container);
    expect(card.querySelector('[data-house-trip-route]')).toBeNull();
    expect(card.querySelector('[data-fill-kicker]')).toBeNull();
    expect(card.querySelector('[data-gold-swash]')).not.toBeNull();
    expect(card.querySelector('[data-fill-info]')).not.toBeNull();
    expect(container.querySelector('[data-fill-picture]')).not.toBeNull();
  });

  it('gives the map’s open part to the card when everything it can spare is out and the words still don’t fit; the hook and button always stay', async () => {
    measure({ width: 336, height: 310, overflowing: (el) => el.hasAttribute('data-house-trip-card') });
    const { container } = show();
    await waitFor(() => expect(container.querySelector('[data-fill-picture]')).toBeNull());
    expect(ad(container).getAttribute('data-fill-level')).toBe(String(TRIP_DROPS.column.length));
    expect(container.querySelector('[data-house-trip-tag]')).toBeNull();
    expect(container.querySelector('[data-fill-hook]')).not.toBeNull();
    expect(container.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('leaves the route out when it’s too narrow to read, and nothing else', async () => {
    measure({ width: 560, height: 760, routeCramped: true });
    const { container } = show();
    await waitFor(() => expect(container.querySelector('[data-house-trip-route]')).toBeNull());
    expect(ad(container).getAttribute('data-fill-level')).toBe('0');
    expect(container.querySelector('[data-fill-kicker]')).not.toBeNull();
    expect(container.querySelector('[data-fill-info]')).not.toBeNull();
  });

  it('takes the tag off the map when it would leave the pins no room, keeping the open part', async () => {
    measure({ width: 336, height: 310, area: { width: 312, height: 110 }, tag: { width: 220, height: 70 } });
    const { container } = show();
    await waitFor(() => expect(container.querySelector('[data-house-trip-tag]')).toBeNull());
    expect(container.querySelector('[data-fill-picture]')).not.toBeNull();
  });

  it('gives the card the whole box when the open part is too small for the pins', async () => {
    measure({ width: 336, height: 310, area: { width: 312, height: 60 } });
    const { container } = show();
    await waitFor(() => expect(container.querySelector('[data-fill-picture]')).toBeNull());
    expect(container.querySelector('[data-fill-cta]')).not.toBeNull();
  });

  it('takes the tight fit when the button is wider than its room', async () => {
    measure({ width: 180, height: 280, button: 190 });
    const { container } = show();
    await waitFor(() => expect(ad(container).hasAttribute('data-fill-tight')).toBe(true));
  });

  it('calls its kicker just "Trips" in a narrow box', async () => {
    measure({ width: 236, height: 602 });
    const { container } = show();
    await waitFor(() => expect(container.querySelector('[data-fill-kicker]')?.textContent).toBe('Trips'));
  });

  it('is drawn hidden until its box is measured', () => {
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() => ({ width: 0, height: 0, top: 0, left: 0, right: 0, bottom: 0, x: 0, y: 0 }));
    const { container } = show();
    expect(ad(container).className).toContain('invisible');
    expect(ad(container).hasAttribute('data-fill-layout')).toBe(false);
  });

  it('tells analytics only which card was chosen, and lets its slot know', async () => {
    measure({ width: 560, height: 760 });
    const onOpen = vi.fn();
    const { container } = show({ onOpen });
    await waitFor(() => expect(ad(container).getAttribute('data-fill-layout')).toBe('column'));
    fireEvent.click(ad(container));
    expect(trackHouseCardChosen).toHaveBeenCalledWith('trips');
    expect(onOpen).toHaveBeenCalled();
  });
});

describe('HouseCardTile filling a box with the trips card', () => {
  const draw = (props) =>
    render(
      <AuthContext.Provider value={{ user: null }}>
        <MemoryRouter>
          <HouseCardTile cardKey='trips' href='/maps/demo/trips' {...props} />
        </MemoryRouter>
      </AuthContext.Provider>,
    );

  it('draws its first version as a trip (HouseTripFill), with its example trip; not filling, as before', async () => {
    measure({ width: 560, height: 760 });
    const filled = draw({ fill: true, look: 'first' });
    const link = filled.container.querySelector('a[data-house-card="trips"]');
    expect(link.getAttribute('data-house-look')).toBe('trip');
    expect(link.getAttribute('href')).toBe('/maps/demo/trips');
    await waitFor(() => expect(link.querySelector('[data-house-trip-countdown]')?.textContent).toBe('12 days until Japan In Spring'));
    filled.unmount();
    const banner = draw({});
    expect(banner.container.querySelector('a[data-house-look="trip"]')).toBeNull();
  });

  // 31 Dec 2026, the user, of its photo spread version (HouseSpreadFill): "ok these look great. use these"
  it('is dealt into the boxes in its photo spread version', () => {
    measure({ width: 560, height: 760 });
    expect(HOUSE_FILL_CARDS).toContain('trips');
    const link = draw({ fill: true }).container.querySelector('a[data-house-card="trips"]');
    expect(link.getAttribute('data-house-look')).toBe('spread');
  });
});

describe('HouseTripMap', () => {
  it('draws the world to the box’s edges, and the stops as the trip page’s pins in the open part only', async () => {
    const { default: HouseTripMap } = await vi.importActual('@/components/plans/HouseTripMap');
    const stops = TRIPS.stops;
    const { container, rerender } = render(<HouseTripMap width={560} height={760} area={{ x: 12, y: 80, w: 536, h: 300 }} stops={stops} />);
    const svg = container.querySelector('svg[data-house-trip-map]');
    expect(svg.getAttribute('preserveAspectRatio')).toBe('none');
    expect(svg.getAttribute('class')).toContain('poster-look');
    expect(svg.querySelectorAll(':scope > path').length).toBe(7);
    expect([...svg.querySelectorAll('[data-trip-stop-mark]')].map((mark) => mark.getAttribute('data-trip-stop-mark'))).toEqual(['1', '2', '3']);
    // The route between them as the trip page draws it, dashed navy, never red
    expect(svg.querySelectorAll('[data-trip-leg]').length).toBe(2);
    expect(svg.querySelector('[data-trip-leg] path').getAttribute('class')).toContain('stroke-atlas-night');
    rerender(<HouseTripMap width={560} height={760} area={null} stops={stops} />);
    expect(container.querySelector('[data-trip-stop-mark]')).toBeNull();
    expect(container.querySelectorAll('svg[data-house-trip-map] > path').length).toBe(7);
  });
});
