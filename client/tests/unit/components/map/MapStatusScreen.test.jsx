import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render, screen } from '@testing-library/react';
import MapStatusScreen from '@/components/map/MapStatusScreen';
import StampLoading from '@/components/map/StampLoading';
import MapBackground from '@/components/map/MapBackground';
import MapDesignStyle from '@/components/map/MapDesignStyle';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import { createValueStore } from '@/utils/map/valueStore';
import { createLoadingProgress } from '@/utils/map/loadingProgress';
import { withProviders } from './helpers';

afterEach(() => vi.useRealTimers());

describe('MapStatusScreen', () => {
  it('is the page’s main while loading, saying so over the stamps', () => {
    const { container } = render(withProviders(<MapStatusScreen loading />));
    const main = container.querySelector('main#main-content');
    expect(main).not.toBeNull();
    // The loading bar, and "Loading", no dots, under it (8 Dec 2026, the user's wishes)
    expect(screen.getByRole('status').textContent).toBe('Loading');
    const word = screen.getByRole('status');
    const bar = container.querySelector('[data-loading-bar]');
    expect(bar.compareDocumentPosition(word) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    // On the site's navy, which never changes colour
    expect(main.className).toContain('bg-atlas-night');
    expect(main.className).not.toContain('animate-ocean');
    expect(bar.querySelector('[role="progressbar"]').getAttribute('aria-label')).toBe('Loading the map');
    // The stamps stay under them both
    expect(bar.parentElement.className).toContain('z-10');
    expect(main.hasAttribute('data-map-style')).toBe(false);
    // The page's hidden h1 while it loads, named by the page
    expect(container.querySelector('h1.sr-only').textContent).toBe('Opening the map');
    render(withProviders(<MapStatusScreen loading heading='Opening the shared map' />));
    expect([...document.querySelectorAll('h1')].map((h) => h.textContent)).toContain('Opening the shared map');
  });

  it('is a layer of its own over the map, which the tests wait on', () => {
    const { container } = render(withProviders(<MapStatusScreen loading overlay title='Opening the map…' />));
    expect(container.querySelector('main')).toBeNull();
    expect(container.querySelector('[data-map-loading]').getAttribute('class')).toContain('fixed');
    expect(screen.getByRole('status').textContent).toBe('Opening the map…');
    // The map page under it already has its h1
    expect(container.querySelector('h1')).toBeNull();
  });

  it('fills the overlay’s bar with the jobs it waits on', () => {
    const progress = createLoadingProgress();
    progress.start('map-1', ['photos', 'moments']);
    const { container } = render(withProviders(<MapStatusScreen loading overlay progress={progress} />));
    const filled = () => Number(container.querySelector('[role="progressbar"]').getAttribute('aria-valuenow'));
    const start = filled();
    act(() => progress.done('photos'));
    expect(filled()).toBeGreaterThanOrEqual(60);
    expect(filled()).toBeGreaterThan(start);
  });

  it('says when the map can’t open, with a way home, and no loading bar', () => {
    const { container } = render(withProviders(<MapStatusScreen title='Map not found' message='It may have been deleted.' />));
    expect(container.querySelector('[data-loading-bar]')).toBeNull();
    expect(container.querySelector('h1').textContent).toBe('Map not found');
    expect(screen.getByText('It may have been deleted.')).toBeTruthy();
    expect(container.querySelector('a').getAttribute('href')).toBe('/');
  });

  it('takes its own way out', () => {
    render(withProviders(<MapStatusScreen title='Sign in'><a href='/login'>Sign in</a></MapStatusScreen>));
    expect(screen.queryByText('Back to the home page')).toBeNull();
  });

  it('is in the viewer’s map style from the start, its card and words in the site’s atlas look', () => {
    const root = document.documentElement;
    const { container, unmount } = render(withProviders(<MapStatusScreen loading styleId='starry' />));
    expect(container.querySelector('main').getAttribute('data-map-style')).toBe('starry');
    // The containers are the atlas's in every style (4 Dec 2026, the user's wish)
    expect(root.dataset.siteLook).toBe('atlas');
    expect(root.hasAttribute('data-map-theme')).toBe(false);
    unmount();
    expect(root.dataset.siteLook).toBeUndefined();
    // Black and white greys the page
    const { unmount: unmountMono } = render(withProviders(<MapStatusScreen loading styleId='mono' />));
    expect(root.hasAttribute('data-mono')).toBe(true);
    unmountMono();
    expect(root.hasAttribute('data-mono')).toBe(false);
    // An unknown style is the standard one
    const { container: other } = render(withProviders(<MapStatusScreen loading styleId='galaxy' />));
    expect(other.querySelector('main').getAttribute('data-map-style')).toBe('animated');
  });

  it('keeps its stamps in their own inks (a poster-look island)', () => {
    const { container } = render(withProviders(<MapStatusScreen loading />));
    expect(container.querySelector('.poster-look')).toBeTruthy();
  });
});

describe('StampLoading', () => {
  const designs = (container) => [...container.querySelectorAll('svg[viewBox="-160 -120 320 240"]')];

  it('presses one stamp at once and another every 0.38 s, never the same one twice on screen', () => {
    vi.useFakeTimers();
    const { container } = render(<StampLoading />);
    expect(container.firstChild.getAttribute('aria-hidden')).toBe('true');
    expect(designs(container).length).toBe(1);
    act(() => {
      vi.advanceTimersByTime(380 * 4);
    });
    expect(designs(container).length).toBe(5);
    act(() => {
      vi.advanceTimersByTime(380 * (LOADING_STAMPS.length + 10));
    });
    // At most one of each: a stamp's earlier copy goes as it's pressed again
    expect(designs(container).length).toBe(LOADING_STAMPS.length);
  });

  // One loading screen for a whole load (MapLoading): nothing is handed on, and a screen drawn
  // again later (another map) starts its own stamps
  it('starts its own stamps each time it is drawn', () => {
    vi.useFakeTimers();
    const first = render(<StampLoading />);
    act(() => {
      vi.advanceTimersByTime(380 * 3);
    });
    expect(designs(first.container).length).toBe(4);
    first.unmount();
    const { container } = render(<StampLoading />);
    expect(designs(container).length).toBe(1);
  });
});

describe('MapBackground', () => {
  it('shows a design’s picture over the sea', () => {
    const { container } = render(<MapBackground styleId='animated' animatedSea pictureUrl='https://x/sea.webp' />);
    const box = container.querySelector('[data-design-picture]');
    expect(box.querySelector('img').getAttribute('src')).toBe('https://x/sea.webp');
    expect(box.getAttribute('class')).not.toContain('animate-ocean');
  });

  it('animates the plain sea only when asked', () => {
    expect(render(<MapBackground styleId='animated' animatedSea />).container.firstChild.getAttribute('class')).toContain('animate-ocean');
    expect(render(<MapBackground styleId='mono' animatedSea={false} />).container.firstChild.getAttribute('class')).not.toContain('animate-ocean');
  });

  // 13 Dec 2026, the user's wish: the sea stands still while a menu from the menu bar is open
  it('holds the animated sea where it is when paused, and says which sea it is', () => {
    const moving = render(<MapBackground styleId='animated' animatedSea />).container.firstChild;
    expect(moving.getAttribute('data-sea')).toBe('animated');
    expect(moving.hasAttribute('data-sea-paused')).toBe(false);
    const paused = render(<MapBackground styleId='animated' animatedSea paused />).container.firstChild;
    expect(paused.hasAttribute('data-sea-paused')).toBe(true);
    expect(paused.getAttribute('class')).toContain('animate-ocean');
    // A still sea has nothing to pause
    const still = render(<MapBackground styleId='animated' animatedSea={false} paused />).container.firstChild;
    expect(still.getAttribute('data-sea')).toBe('still');
    expect(still.hasAttribute('data-sea-paused')).toBe(false);
  });

  it('draws a style’s artwork as a picture filling the screen', () => {
    const { container } = render(<MapBackground styleId='starry' />);
    const picture = container.querySelector('picture');
    expect(picture.getAttribute('aria-hidden')).toBe('true');
    expect(picture.querySelector('img').getAttribute('src')).toMatch(/starry-night/);
  });
});

describe('MapDesignStyle', () => {
  it('writes the design’s colours as a style sheet for the map', () => {
    const { container } = render(<MapDesignStyle design={{ shown: true, names: '#112233', hover: '#00ff00', countries: { FR: '#aabbcc' } }} />);
    const css = container.querySelector('style').textContent;
    expect(css).toContain('--map-names:#112233');
    expect(css).toContain('--map-hover:#00ff00');
    expect(css).toContain('[data-map-design] svg g[data-code="FR"]:not(:hover){fill:#aabbcc}');
  });

  it('writes nothing for an empty design, and lets nothing unsafe in', () => {
    expect(render(<MapDesignStyle design={null} />).container.innerHTML).toBe('');
    expect(render(<MapDesignStyle design={{ names: 'red;}body{x:y', countries: { fr: '#000000' } }} />).container.innerHTML).toBe('');
  });

  it('follows the preview while Settings changes the design', () => {
    const preview = createValueStore(null);
    const { container } = render(<MapDesignStyle design={{ grid: '#010101' }} preview={preview} />);
    expect(container.querySelector('style').textContent).toContain('--map-grid:#010101');
    act(() => preview.set({ grid: '#020202' }));
    expect(container.querySelector('style').textContent).toContain('--map-grid:#020202');
    act(() => preview.set(null));
    expect(container.querySelector('style').textContent).toContain('--map-grid:#010101');
  });
});
