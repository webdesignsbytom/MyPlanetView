// The map's saved slideshows dialog (components/shows/SavedShowsDialog.jsx), opened from the photo
// album's "Saved slideshows": a wide dialog over the whole page holding MapShowsSection, locked
// until the email address is verified (audit 3, 23 Dec 2026: every other test replaced it).
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';

const verify = vi.hoisted(() => ({ locked: false }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: () => verify.locked }));
vi.mock('@/components/shows/MapShowsSection', () => ({
  default: ({ mapId, locked }) => <div data-shows-section={mapId} data-locked={String(locked)} />,
}));

const { default: SavedShowsDialog } = await import('@/components/shows/SavedShowsDialog');

afterEach(() => {
  cleanup();
  verify.locked = false;
});

describe('the saved slideshows dialog', () => {
  it('opens over the whole page with its title and the map’s slideshows', () => {
    const { container } = render(
      <div data-album>
        <SavedShowsDialog mapId='map-7' onClose={() => {}} />
      </div>,
    );
    expect(screen.getByText('Saved slideshows')).toBeTruthy();
    const section = document.querySelector('[data-shows-section]');
    expect(section.getAttribute('data-shows-section')).toBe('map-7');
    expect(section.getAttribute('data-locked')).toBe('false');
    // Portalled to the page's body, not drawn inside the album
    expect(container.querySelector('[data-shows-section]')).toBeNull();
    expect(section.closest('[data-album]')).toBeNull();
  });

  it('locks the changes until the email address is verified', () => {
    verify.locked = true;
    render(<SavedShowsDialog mapId='map-7' onClose={() => {}} />);
    expect(document.querySelector('[data-shows-section]').getAttribute('data-locked')).toBe('true');
  });

  it('closes from its close stamp', () => {
    const onClose = vi.fn();
    render(<SavedShowsDialog mapId='map-7' onClose={onClose} />);
    fireEvent.click(screen.getByLabelText('Close'));
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
