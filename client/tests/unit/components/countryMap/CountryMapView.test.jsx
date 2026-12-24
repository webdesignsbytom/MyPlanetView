import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import LU from '@/utils/map/countryMaps/LU.js';
import BE from '@/utils/map/countryMaps/BE.js';
import XN from '@/utils/map/countryMaps/XN.js';
import AQ from '@/utils/map/countryMaps/AQ.js';

// A country's own map (components/countryMap/CountryMapView.jsx) on a phone (23 Nov 2026, the
// user's report: panning was jerky and delayed, unlike the world map's): a finger's drag is
// the map's own (touch-action none), and a zoom step redraws only the layers drawn by zoom,
// never the whole view. The viewport is a stand-in whose zoom the test sets; the data is
// Luxembourg's real map (Belgium's for the models' order: it draws seven).

const zoomStore = vi.hoisted(() => {
  let zoom = 1;
  const listeners = new Set();
  return {
    get: () => zoom,
    set(next) {
      zoom = next;
      listeners.forEach((listener) => listener());
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    reset() {
      zoom = 1;
      listeners.clear();
    },
  };
});
// How many times the view itself rendered: it asks for its viewport once a render
const viewRenders = vi.hoisted(() => ({ count: 0 }));

vi.mock('@/hooks/useMapViewport', async (importOriginal) => {
  const actual = await importOriginal();
  const viewport = {
    svgRef: () => {},
    handlers: {},
    getZoom: () => zoomStore.get(),
    subscribe: (listener) => zoomStore.subscribe(listener),
    focusOn: () => {},
    afterTap: (action) => action(),
    zoomIn: () => {},
    zoomOut: () => {},
    reset: () => {},
  };
  return {
    ...actual,
    default: () => {
      viewRenders.count += 1;
      return viewport;
    },
  };
});

vi.mock('@/hooks/useCountryMapData', () => ({
  default: ({ code }) => ({ geo: { BE, XN, AQ }[code] ?? LU, statuses: new Map([['LU-D', 'VISITED']]), pins: [], error: null, setStatus: () => {} }),
}));

// A model's card, which loads its facts and photos, as its name alone
vi.mock('@/components/countryMap/LandmarkModelCard', () => ({ default: ({ model }) => <div data-model-card={model.id} /> }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackModelCardOpened: vi.fn() }));

const { default: CountryMapView } = await import('@/components/countryMap/CountryMapView');
const { trackModelCardOpened } = await import('@/utils/analytics/siteActions');
const { visitedCss } = await import('@/utils/map/mapDesign');

const draw = () => render(<CountryMapView code='LU' source={{ mapId: 'map-1' }} canEdit onClose={() => {}} />);

beforeEach(() => {
  zoomStore.reset();
  viewRenders.count = 0;
  vi.clearAllMocks();
});
afterEach(() => zoomStore.reset());

describe('CountryMapView', () => {
  it('counts a model’s card opened for analytics, once, never which model', () => {
    const { container } = draw();
    expect(trackModelCardOpened).not.toHaveBeenCalled();
    fireEvent.click(container.querySelector('button[aria-label^="List the "]'));
    fireEvent.click(container.querySelector('[data-list-model="bock-casemates"]'));
    expect(container.querySelector('[data-model-card="bock-casemates"]')).not.toBeNull();
    expect(trackModelCardOpened).toHaveBeenCalledTimes(1);
    expect(trackModelCardOpened).toHaveBeenCalledWith();
  });

  // 15 Dec 2026, the user's report: models overlapped badly, a lower one hidden behind the one
  // above it. What's drawn last is on top, so they're drawn from the top of the map down
  it('draws a model lower down the map after, so in front of, the ones above it', () => {
    const { container } = render(<CountryMapView code='BE' source={{ mapId: 'map-1' }} canEdit onClose={() => {}} />);
    const models = [...container.querySelectorAll('svg[role="application"] [data-landmark-model]')];
    expect(models.length).toBe(10);
    const spots = models.map((model) => Number(model.getAttribute('transform').match(/translate\(\S+ (\S+)\)/)[1]));
    expect(spots).toEqual([...spots].sort((a, b) => a - b));
    // Not merely the list's order, which is A to Z
    const ids = models.map((model) => model.getAttribute('data-landmark-model'));
    expect(ids).not.toEqual([...ids].sort());
    // and a zoom step keeps it
    act(() => zoomStore.set(4));
    expect([...container.querySelectorAll('svg[role="application"] [data-landmark-model]')].map((model) => model.getAttribute('data-landmark-model'))).toEqual(ids);
  });

  it('keeps a finger’s drag and pinch for the map, as the world map does', () => {
    const { container } = draw();
    const svg = container.querySelector('svg[role="application"]');
    expect(svg.getAttribute('class').split(/\s+/)).toContain('touch-none');
  });

  it('redraws only the layers drawn by zoom when the zoom changes', () => {
    const { container } = draw();
    const names = () => container.querySelector('svg[role="application"] g.fill-map-names');
    const before = Number(names().getAttribute('font-size'));
    const rendersBefore = viewRenders.count;

    act(() => zoomStore.set(4));

    // The names shrink on screen-scale (four times closer, a quarter the map units)...
    expect(Number(names().getAttribute('font-size'))).toBeCloseTo(before / 4, 6);
    // ...and the view itself didn't render again
    expect(viewRenders.count).toBe(rendersBefore);
  });

  // The Christmas map (3 Dec 2026): its papers on a country's own map too, kept the same size on
  // screen as the zoom changes, without drawing the view again
  it('draws the Christmas papers on the Christmas map, sized by the zoom', () => {
    const { container } = render(<CountryMapView code='LU' source={{ mapId: 'map-1' }} canEdit christmas onClose={() => {}} />);
    const svg = container.querySelector('svg[role="application"]');
    expect(svg.querySelector('pattern#mpv-xmas-red')).not.toBeNull();
    expect(svg.querySelector('pattern#mpv-xmas-green')).not.toBeNull();
    expect(svg.querySelector('[data-state="LU-D"]').getAttribute('data-status')).toBe('VISITED');
    const scale = () => Number(svg.querySelector('pattern#mpv-xmas-red').getAttribute('patternTransform').match(/scale\(([^)]+)\)/)[1]);
    const before = scale();
    const rendersBefore = viewRenders.count;
    act(() => zoomStore.set(4));
    expect(scale()).toBeCloseTo(before / 4, 6);
    expect(viewRenders.count).toBe(rendersBefore);
    expect(draw().container.querySelector('pattern#mpv-xmas-red')).toBeNull();
  });

  // 22 Dec 2026, the user's wish: Antarctica and the North Pole open maps of their own, seen from
  // above the pole, in the world map's ice, with no states
  it('draws Antarctica’s and the North Pole’s maps in the ice, with no states, the North Pole’s lands faint under a grid', () => {
    for (const code of ['AQ', 'XN']) {
      const { container, unmount } = render(<CountryMapView code={code} source={{ mapId: 'map-1' }} canEdit onClose={() => {}} />);
      const svg = container.querySelector('svg[role="application"]');
      expect(container.querySelector('[data-state]'), code).toBeNull();
      expect(svg.querySelector('g.fill-map-ice path'), code).not.toBeNull();
      // Nothing to press on the ice: it isn't a state
      expect(svg.querySelector('g.fill-map-ice').classList.contains('cursor-pointer'), code).toBe(false);
      expect(container.querySelector('[data-state-count]'), code).toBeNull();
      expect(svg.getAttribute('aria-label'), code).not.toMatch(/its /);
      const hint = document.getElementById(svg.getAttribute('aria-describedby'))?.textContent ?? container.textContent;
      expect(hint, code).toMatch(/Every (landmark and )?pin is also in the list, top left\./);
      unmount();
    }
    const { container } = render(<CountryMapView code='XN' source={{ mapId: 'map-1' }} canEdit onClose={() => {}} />);
    expect(container.querySelectorAll('[data-polar-grid] path').length).toBe(XN.grid.length);
    expect(container.querySelectorAll('[data-polar-backdrop] path').length).toBe(XN.backdrop.length);
  });

  it('still draws every state, as the map stands with it', () => {
    const { container } = draw();
    expect(container.querySelector('[data-state="LU-D"]').getAttribute('data-status')).toBe('VISITED');
    expect(container.querySelectorAll('[data-state]').length).toBe(LU.areas.filter((area) => area.code).length);
  });

  // 14 Dec 2026, the user's report: "Colours of map dont change when visited country region": a
  // visited state kept its pastel whatever the map's visited look, and with "A colour" its star
  // went too, so it looked never visited. The look's own rules (visitedCss) now reach it
  it('gives a visited state the map’s visited colour, and hides its star with the colour alone', () => {
    const { container } = render(
      <div data-map-page=''>
        <CountryMapView code='LU' source={{ mapId: 'map-1' }} canEdit onClose={() => {}} />
      </div>,
    );
    const css = visitedCss({ visitedLook: 'COLOUR', visitedColour: '#aa0000' });
    const rule = (part) => css.match(new RegExp(`([^}]*)\\{${part}`))[1].trim();
    const filled = rule('fill:var\\(--map-visited\\)');
    const hidden = rule('display:none');
    const visited = container.querySelector('[data-state="LU-D"]');
    expect(visited.getAttribute('data-been')).toBe('true');
    expect(visited.matches(filled)).toBe(true);
    const other = container.querySelector('[data-state="LU-L"]');
    expect(other.getAttribute('data-been')).toBe('false');
    expect(other.matches(filled)).toBe(false);
    // The visited state's star, and only its, the colour alone hides
    const stars = container.querySelectorAll('svg[role="application"] use[href^="#"][data-visit-badge]');
    expect(stars.length).toBe(1);
    expect(stars[0].matches(hidden)).toBe(true);
    // As badges (the default), nothing changes their colour
    expect(visitedCss({ visitedLook: 'BADGE' })).toBe('');
  });

  // 27 Nov 2026, the user's wish: on phones the header was too tall; a third less, as wide
  it('makes its header smaller on phones only, its buttons shorter but as wide', () => {
    const { container } = draw();
    const header = container.querySelector('[data-country-map-header]');
    const classes = (el) => el.getAttribute('class').split(/\s+/);
    const title = classes(header.querySelector('h2'));
    expect(title).toEqual(expect.arrayContaining(['text-2xl', 'phone:text-lg']));
    expect(classes(header.querySelector('[data-state-count]'))).toEqual(expect.arrayContaining(['text-sm', 'phone:text-xs']));
    expect(classes(header.querySelector('img'))).toEqual(expect.arrayContaining(['h-10', 'w-[3.25rem]', 'phone:h-6', 'phone:w-8']));
    // Both buttons (each drawn twice: the wide row and the phone's stacked one)
    const buttons = [...header.querySelectorAll('button')];
    expect(buttons.map((button) => button.textContent)).toEqual(['World map', 'Add a pin', 'World map', 'Add a pin']);
    for (const button of buttons) {
      // 40px, and on phones 28px with a thinner ring, its words a size smaller and on one line
      expect(classes(button)).toEqual(expect.arrayContaining(['h-10', 'border-4', 'text-sm', 'whitespace-nowrap', 'phone:h-7', 'phone:border-[3px]', 'phone:text-xs']));
    }
  });

  // 8 Dec 2026, the user's wish: the header's buttons in the close stamp's look, as the country
  // ticket's "Open country"
  it('draws its buttons as the map’s stamps, “Add a pin” pressed in while it waits', () => {
    const { container } = draw();
    const header = container.querySelector('[data-country-map-header]');
    const look = ['rounded-full', 'border-double', 'border-poster-red', 'shadow-paper'];
    for (const button of header.querySelectorAll('button')) {
      expect([...button.classList]).toEqual(expect.arrayContaining([...look, 'bg-poster-paper', 'text-poster-red']));
      expect(button.classList.contains('btn-paper')).toBe(false);
    }
    const addPin = [...header.querySelectorAll('button')].find((button) => button.textContent === 'Add a pin');
    fireEvent.click(addPin);
    for (const button of header.querySelectorAll('button[aria-pressed="true"]')) {
      expect(button.textContent).toBe('Cancel');
      expect([...button.classList]).toEqual(expect.arrayContaining([...look, 'bg-poster-red', 'text-(--poster-red-ink)']));
      expect(button.classList.contains('bg-poster-paper')).toBe(false);
    }
    expect(header.querySelectorAll('button[aria-pressed="true"]').length).toBe(2);
  });

  // 15 Dec 2026, the user's wish: "in the left hand side a little section for my 3 trips ...
  // the first image from each trip and the title ... just do desktop"
  it('lists the trips that went there at the bottom left, on wide screens only', () => {
    const trips = [
      { trip: { id: 't1', title: 'Luxembourg 2019' }, cover: 'https://example.com/castle.webp' },
      { trip: { id: 't2', title: 'Back to Luxembourg' }, cover: null },
    ];
    const { container } = render(
      <MemoryRouter>
        <CountryMapView code='LU' source={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />
      </MemoryRouter>,
    );
    const column = container.querySelector('[data-country-map-trips]');
    expect(column.querySelector('h3').textContent).toBe('Trips to Luxembourg');
    expect([...column.querySelectorAll('a')].map((link) => link.getAttribute('href'))).toEqual(['/trips/t1', '/trips/t2']);
    // Hidden on phones, a grid beside the map elsewhere, at the bottom left (the user's wish)
    const wrapper = column.parentElement;
    expect([...wrapper.classList]).toEqual(expect.arrayContaining(['hidden', 'nophone:grid', 'left-3', 'bottom-3', 'content-end']));
  });

  it('opens no trip through a share link, and shows no column with no trips', () => {
    const trips = [{ trip: { id: 't1', title: 'Luxembourg 2019' }, cover: null }];
    const { container } = render(
      <MemoryRouter>
        <CountryMapView code='LU' source={{ shareCode: 'ABCD' }} trips={trips} noTripLinks onClose={() => {}} />
      </MemoryRouter>,
    );
    expect(container.querySelector('[data-country-map-trips] a')).toBeNull();
    expect(container.querySelector('[data-country-map-trip="t1"]')).not.toBeNull();
    expect(draw().container.querySelector('[data-country-map-trips]')).toBeNull();
  });

  // 15 Dec 2026, the user's wish: "it needs a close button in the top right"; a suitcase stamp
  // in its place brings it back, and it stays closed for the visit
  it('closes the trips’ card with its stamp, and brings it back from a suitcase stamp', () => {
    const trips = [{ trip: { id: 't1', title: 'Luxembourg 2019' }, cover: null }];
    const view = () =>
      render(
        <MemoryRouter>
          <CountryMapView code='LU' source={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />
        </MemoryRouter>,
      );
    const { container, getByRole, unmount } = view();
    fireEvent.click(getByRole('button', { name: 'Close the trips to Luxembourg' }));
    expect(container.querySelector('[data-country-map-trips]')).toBeNull();
    const reopen = getByRole('button', { name: 'Show the trips to Luxembourg' });
    expect(document.activeElement).toBe(reopen);
    // Wide screens only, as the card
    expect([...container.querySelector('[data-country-map-trips-stamp]').parentElement.classList]).toEqual(expect.arrayContaining(['hidden', 'nophone:grid', 'bottom-3', 'left-3']));
    expect(sessionStorage.getItem('mpv:countryTripsClosed')).toBe('1');
    unmount();

    // Another country's map, the same visit: still closed
    const again = view();
    expect(again.container.querySelector('[data-country-map-trips]')).toBeNull();
    fireEvent.click(again.getByRole('button', { name: 'Show the trips to Luxembourg' }));
    expect(again.container.querySelector('[data-country-map-trip="t1"]')).not.toBeNull();
    expect(document.activeElement).toBe(again.getByRole('button', { name: 'Close the trips to Luxembourg' }));
    expect(again.container.querySelector('[data-country-map-trips-stamp]')).toBeNull();
    expect(sessionStorage.getItem('mpv:countryTripsClosed')).toBeNull();
  });
});
