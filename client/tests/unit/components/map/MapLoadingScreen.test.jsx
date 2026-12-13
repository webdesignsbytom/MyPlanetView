import React from 'react';
import { afterEach, describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import MapLoadingScreen from '@/components/map/MapLoadingScreen';
import MapLoading from '@/components/map/MapLoading';
import { MAP_SETTINGS_STORAGE_KEY } from '@/utils/map/mapSettings';
import { withProviders } from './helpers';

afterEach(() => localStorage.removeItem(MAP_SETTINGS_STORAGE_KEY));

// The map's own loading screen, shown by App's map routes before the map page can draw it
// (13 Dec 2026, the user's wish: no spinner page first)
describe('MapLoadingScreen', () => {
  it('is the map page’s loading screen: the stamps, the bar and "Loading", the page’s main and h1', () => {
    const { container } = render(withProviders(<MapLoadingScreen />));
    const main = container.querySelector('main#main-content');
    expect(main.className).toContain('bg-atlas-night');
    expect(container.querySelector('[data-loading-bar]')).toBeTruthy();
    expect(container.querySelector('.poster-look')).toBeTruthy();
    expect(screen.getByRole('status').textContent).toBe('Loading');
    expect(container.querySelector('h1.sr-only').textContent).toBe('Opening your map');
    // No spinner
    expect(container.querySelector('.animate-spin')).toBeNull();
  });

  it('is in the map style this browser kept, so Black and white is grey from the first frame', () => {
    localStorage.setItem(MAP_SETTINGS_STORAGE_KEY, JSON.stringify({ style: 'mono' }));
    const { container, unmount } = render(withProviders(<MapLoadingScreen />));
    expect(container.querySelector('main').getAttribute('data-map-style')).toBe('mono');
    expect(document.documentElement.hasAttribute('data-mono')).toBe(true);
    unmount();
    expect(document.documentElement.hasAttribute('data-mono')).toBe(false);
  });

  // App's map routes put the map's one loading screen round it (14 Dec 2026, the user's wish)
  it('is a step on the map’s one loading screen there: the page’s main and h1, under that screen', () => {
    const { container } = render(
      withProviders(
        <MapLoading>
          <MapLoadingScreen />
        </MapLoading>,
      ),
    );
    const main = container.querySelector('main#main-content');
    expect(main.querySelector('h1.sr-only').textContent).toBe('Opening your map');
    expect(main.querySelector('[data-loading-bar]')).toBeNull();
    expect(container.querySelectorAll('[data-loading-bar]').length).toBe(1);
    expect(container.querySelector('[data-map-loading] [data-loading-bar]')).not.toBeNull();
  });
});
