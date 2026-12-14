// The map's one loading screen (src/components/map/MapLoading.jsx, MapLoadingStep.jsx; 14 Dec 2026,
// the user's wish: "Those shouldnt be seperate screens. Just functions lined up on one loading
// screen"). Opening a map waits on the sign-in check, the map page's code, the map's details, the
// map's code, then the map's own jobs: each is a step that says it's waiting, and one screen,
// drawn once round them all, stays up while any is.
import React, { useLayoutEffect } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render, screen } from '@testing-library/react';
import MapLoading from '@/components/map/MapLoading';
import MapLoadingStep from '@/components/map/MapLoadingStep';
import { useMapLoadingProgress } from '@/components/map/mapLoadingContext';
import { createLoadingProgress } from '@/utils/map/loadingProgress';
import { withProviders } from './helpers';

afterEach(() => {
  vi.useRealTimers();
  document.documentElement.removeAttribute('data-mono');
});

const cover = (container) => container.querySelector('[data-map-loading]');
const stampsOf = (container) => [...container.querySelectorAll('[data-loading-stamp]')].map((svg) => svg.getAttribute('data-loading-stamp'));
const filled = (container) => Number(container.querySelector('[role="progressbar"]').getAttribute('aria-valuenow'));
const press = (steps) =>
  act(() => {
    vi.advanceTimersByTime(380 * steps);
  });

// The map page under the screen, waiting on its jobs, with its own <main> and h1
function MapUnder({ name = 'Charlie & Alex’s travels', ready = false, onProgress }) {
  const progress = useMapLoadingProgress();
  useLayoutEffect(() => onProgress?.(progress), [progress, onProgress]);
  return (
    <main id='main-content' tabIndex={-1}>
      <h1 className='sr-only'>{name}</h1>
      {ready ? null : <MapLoadingStep />}
    </main>
  );
}

// The steps in turn, as App's map route draws them
function Opening({ stage, styleId, onProgress }) {
  if (stage === 'session') return <MapLoadingStep page styleId={styleId} heading='Opening your map' />;
  if (stage === 'details') return <MapLoadingStep page styleId={styleId} heading='Opening your map' />;
  if (stage === 'map') return <MapUnder onProgress={onProgress} />;
  if (stage === 'ready') return <MapUnder ready />;
  return <p>This map can’t be opened</p>;
}

const opening = (props) =>
  withProviders(
    <MapLoading>
      <Opening {...props} />
    </MapLoading>,
  );

describe('MapLoading', () => {
  it('is one screen from the first step to the map, its stamps never starting again', () => {
    vi.useFakeTimers();
    const { container, rerender } = render(opening({ stage: 'session' }));
    const first = cover(container);
    const stampsBox = first.querySelector('[data-loading-stamps]');
    expect(first).not.toBeNull();
    // The step is the page's main, with its hidden h1, under the screen
    expect(container.querySelectorAll('#main-content').length).toBe(1);
    expect(container.querySelector('h1').textContent).toBe('Opening your map');
    press(2);
    rerender(opening({ stage: 'details' }));
    press(2);
    rerender(opening({ stage: 'map' }));
    press(2);
    // The same screen and stamps throughout: drawn once
    expect(cover(container)).toBe(first);
    expect(first.querySelector('[data-loading-stamps]')).toBe(stampsBox);
    expect(stampsOf(container)).toEqual(['0', '1', '2', '3', '4', '5', '6']);
    // The map's own main and h1 now, and no other
    expect(container.querySelectorAll('#main-content').length).toBe(1);
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Charlie & Alex’s travels');
    rerender(opening({ stage: 'ready' }));
    expect(cover(container)).toBeNull();
  });

  it('is up in the first frame, before any step has said it’s waiting', () => {
    let upAtFirst = null;
    function FirstFrame() {
      useLayoutEffect(() => {
        upAtFirst = Boolean(document.querySelector('[data-map-loading]'));
      }, []);
      return <MapLoadingStep page heading='Opening your map' />;
    }
    render(
      withProviders(
        <MapLoading>
          <FirstFrame />
        </MapLoading>,
      ),
    );
    expect(upAtFirst).toBe(true);
  });

  it('goes at once when nothing is waiting: the map can’t open, and its own screen shows', () => {
    const { container } = render(opening({ stage: 'error' }));
    expect(cover(container)).toBeNull();
    expect(screen.getByText('This map can’t be opened')).toBeTruthy();
  });

  it('creeps on by the clock, then fills with the map’s jobs, and counts afresh the next time', () => {
    vi.useFakeTimers();
    let progress = null;
    const onProgress = (p) => {
      progress = p;
    };
    const { container, rerender } = render(opening({ stage: 'session', onProgress }));
    press(3);
    const crept = filled(container);
    expect(crept).toBeGreaterThan(0);
    expect(crept).toBeLessThan(20);
    rerender(opening({ stage: 'map', onProgress }));
    expect(progress).not.toBeNull();
    act(() => progress.start('map-1', ['photos', 'badges']));
    expect(filled(container)).toBe(20);
    act(() => progress.done('photos'));
    expect(filled(container)).toBe(60);
    act(() => progress.done('badges'));
    rerender(opening({ stage: 'ready', onProgress }));
    expect(cover(container)).toBeNull();
    // Another map: the screen again, its bar from the start
    rerender(opening({ stage: 'details', onProgress }));
    expect(filled(container)).toBe(0);
    expect(progress.get()).toBeNull();
  });

  it('is grey while a step before the map says this browser kept Black and white, the map deciding after', () => {
    const { rerender } = render(opening({ stage: 'session', styleId: 'mono' }));
    expect(document.documentElement.hasAttribute('data-mono')).toBe(true);
    // The map's own style decides now (MapExperience's useMapTheme), not the screen's
    rerender(opening({ stage: 'map', styleId: 'mono' }));
    expect(document.documentElement.hasAttribute('data-mono')).toBe(false);
  });
});

// A country's own map opening on the world map's page: its code, then its states and pins (14 Dec
// 2026, the user's report: two screens of their own in a row, the stamps flashing out and back,
// on the sea with no bar)
const countryScreen = (container) => container.querySelector('[data-country-map-loading]');

function CountryOpening({ stage }) {
  if (stage === 'code') return <MapLoadingStep inMap />;
  if (stage === 'error') return <p role='alert'>This country’s map could not be loaded.</p>;
  return <section data-country-map='FR'>{stage === 'data' ? <MapLoadingStep inMap /> : null}</section>;
}

// As the map page has it: the map's own screen round the page, the country's in the map's place
const countryOpening = (stage) =>
  withProviders(
    <MapLoading>
      <main id='main-content' tabIndex={-1}>
        <MapLoading inMap>
          <CountryOpening stage={stage} />
        </MapLoading>
      </main>
    </MapLoading>,
  );

describe('MapLoading in the map’s place (a country’s own map)', () => {
  it('is one screen from its code to its states and pins, the same as the map’s, its stamps never starting again', () => {
    vi.useFakeTimers();
    const { container, rerender } = render(countryOpening('code'));
    const first = countryScreen(container);
    expect(first).not.toBeNull();
    const stampsBox = first.querySelector('[data-loading-stamps]');
    press(2);
    rerender(countryOpening('data'));
    press(2);
    expect(countryScreen(container)).toBe(first);
    expect(first.querySelector('[data-loading-stamps]')).toBe(stampsBox);
    expect(stampsOf(container)).toEqual(['0', '1', '2', '3', '4']);
    // The map's look: the navy, the bar with its plane, train and bus, "Loading"
    expect(first.className).toContain('bg-atlas-night');
    expect(first.querySelector('[data-loading-bar]')).not.toBeNull();
    expect(first.querySelector('[role="status"]').textContent).toBe('Loading');
    rerender(countryOpening('ready'));
    expect(countryScreen(container)).toBeNull();
  });

  it('fills the map’s place, never the whole page, so the toolbar stays usable', () => {
    const { container } = render(countryOpening('code'));
    const inPlace = countryScreen(container);
    expect(inPlace.className).toContain('absolute inset-0');
    expect(inPlace.className).not.toContain('fixed');
    // The map's own screen has nothing to wait on, so it isn't up over the page
    expect(cover(container)).toBeNull();
    // The map under it keeps its style: the screen sets none
    expect(inPlace.hasAttribute('data-map-style')).toBe(false);
  });

  it('goes at once when the country’s map can’t be loaded', () => {
    const { container } = render(countryOpening('error'));
    expect(countryScreen(container)).toBeNull();
    expect(screen.getByRole('alert')).toBeTruthy();
  });

  it('creeps on by the clock', () => {
    vi.useFakeTimers();
    const { container } = render(countryOpening('code'));
    press(3);
    expect(filled(container)).toBeGreaterThan(0);
  });
});

describe('MapLoadingStep', () => {
  it('draws the map’s screen in the map’s place outside MapLoading', () => {
    const { container } = render(withProviders(<MapLoadingStep inMap />));
    expect(countryScreen(container).className).toContain('absolute inset-0');
    expect(cover(container)).toBeNull();
    expect(container.querySelector('[data-loading-bar]')).not.toBeNull();
  });

  it('draws the loading screen itself outside MapLoading: the page’s, with its main and h1', () => {
    const { container } = render(withProviders(<MapLoadingStep page heading='Opening your map' />));
    const main = container.querySelector('main#main-content');
    expect(main.querySelector('[data-loading-bar]')).not.toBeNull();
    expect(main.querySelector('h1').textContent).toBe('Opening your map');
  });

  it('draws the screen over the map outside MapLoading, filled by its own jobs', () => {
    const progress = createLoadingProgress();
    progress.start('map-1', ['photos']);
    const { container } = render(withProviders(<MapLoadingStep progress={progress} />));
    expect(cover(container)).not.toBeNull();
    expect(container.querySelector('h1')).toBeNull();
    expect(filled(container)).toBe(20);
  });
});
