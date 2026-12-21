import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import MapAddPhotosSection from '@/components/map/MapAddPhotosSection';

// Settings' "Import and download": the ways to put photos on the map (22 Dec 2026, the user's wish:
// "just in case people get lost on such a big site")
const MAP = { id: 'map-1', name: 'Our trips' };
const show = (props) => render(<MemoryRouter><MapAddPhotosSection map={MAP} {...props} /></MemoryRouter>);

describe('MapAddPhotosSection', () => {
  it('opens the upload panel and links to the photo scan for this map', () => {
    const onAddPhotos = vi.fn();
    const { container } = show({ onAddPhotos, scanHref: '/scan?map=map-1' });
    expect(screen.getByText('Add your photos').tagName).toBe('H3');
    expect(container.textContent).toContain('Each photo goes on “Our trips” in the country it was taken in.');
    expect(container.textContent).toContain('Scan a whole folder');
    fireEvent.click(screen.getByText('Add photos').closest('button'));
    expect(onAddPhotos).toHaveBeenCalledTimes(1);
    expect(screen.getByText('Scan a folder of photos').closest('a').getAttribute('href')).toBe('/scan?map=map-1');
  });

  it('gives an editor who can’t scan only “Add photos”, and nothing with neither', () => {
    const { container } = show({ onAddPhotos: vi.fn() });
    expect(screen.getByText('Add photos')).toBeTruthy();
    expect(container.querySelector('[data-scan-link]')).toBeNull();
    expect(container.textContent).not.toContain('Scan a whole folder');
    expect(show({}).container.querySelector('[data-settings-add-photos]')).toBeNull();
  });
});
