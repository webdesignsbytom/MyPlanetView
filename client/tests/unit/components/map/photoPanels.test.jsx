import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import UnplacedPhotosPanel from '@/components/map/UnplacedPhotosPanel';

// The grid has tests of its own: a stand-in that shows what it got (the photo album's tests:
// MapPhotosPanel.test.jsx)
vi.mock('@/components/photos/PhotoGrid', () => ({
  // Its first page loading, its loading page in its place, and with no photos its empty page, as the real one
  default: (props) =>
    props.loadingPage && props.loading && !props.photos.length ? props.loadingPage : props.emptyPage && !props.loading && !props.photos.length && !props.error ? props.emptyPage : (
    <div
      data-grid
      data-empty={props.emptyText}
      data-headed={String(Boolean(props.heading))}
      data-has-more={String(props.hasMore)}
      data-movable={String(Boolean(props.onMove))}
      data-load-on-scroll={String(Boolean(props.loadOnScroll))}
      data-plain={String(Boolean(props.plain))}
    >
      {props.photos.map((photo) => (
        <button key={photo.id} type='button' onClick={() => props.onOpen(photo)}>
          {props.caption ? props.caption(photo) : photo.id}
        </button>
      ))}
      {props.onMove ? (
        <button type='button' onClick={() => props.onMove('p2', 'p1')}>
          Move
        </button>
      ) : null}
    </div>
    ),
}));
const page = (overrides = {}) => ({
  photos: [
    { id: 'p1', countryCode: 'FR' },
    { id: 'p2', countryCode: null },
  ],
  loading: false,
  error: null,
  nextCursor: 'c2',
  loadMore: vi.fn(),
  reload: vi.fn(),
  movePhoto: vi.fn(),
  ...overrides,
});

describe('UnplacedPhotosPanel', () => {
  it('tells an editor how to give a photo its country, and lets them reorder', () => {
    const photos = page();
    const onOpenPhoto = vi.fn();
    const { container } = render(<UnplacedPhotosPanel photos={photos} canEdit onOpenPhoto={onOpenPhoto} onClose={() => {}} />);
    expect(screen.getByText(/Open one and choose Edit to give it a country/)).toBeTruthy();
    expect(container.querySelector('[data-grid]').getAttribute('data-empty')).toBe('Every photo has a country now.');
    fireEvent.click(screen.getByText('p1'));
    expect(onOpenPhoto).toHaveBeenCalledWith(photos.photos[0]);
    fireEvent.click(screen.getByText('Move'));
    expect(photos.movePhoto).toHaveBeenCalledWith('p2', 'p1', 'country');
  });

  it('only explains to a viewer, who can’t reorder', () => {
    const { container } = render(<UnplacedPhotosPanel photos={page()} canEdit={false} onOpenPhoto={() => {}} onClose={() => {}} />);
    expect(screen.getByText('These photos have no country yet, so they aren’t on the map.')).toBeTruthy();
    expect(container.querySelector('[data-grid]').getAttribute('data-movable')).toBe('false');
  });
});
