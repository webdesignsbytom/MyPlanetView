import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import MapPhotosPanel from '@/components/map/MapPhotosPanel';
import UnplacedPhotosPanel from '@/components/map/UnplacedPhotosPanel';
import usePhotoPage from '@/hooks/usePhotoPage';
import usePhotoGroups from '@/hooks/usePhotoGroups';
import { ALBUM_VIEW_KEY } from '@/utils/photos/photoFolders';

vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoGroups', () => ({ default: vi.fn(() => ({ groups: null, loading: false, error: null })) }));
// The grid and the album viewer have tests of their own: stand-ins that show what they got
vi.mock('@/components/photos/PhotoGrid', () => ({
  default: (props) => (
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
// The album's search (its own tests: tests/unit/components/photos/AlbumSearch.test.jsx)
vi.mock('@/components/photos/AlbumSearch', () => ({
  default: (props) => (
    <div data-album-search={props.source.mapId} data-can-tag={String(props.canTag)} data-version={props.version}>
      <button type='button' onClick={() => props.onPlay({ source: { mapId: 'map-1', search: { tag: 'sunset' } }, title: 'sunset' })}>
        Play these
      </button>
    </div>
  ),
}));
vi.mock('@/components/photos/PhotoAlbumViewer', () => ({
  default: (props) => (
    <div data-album-index={props.index}>
      <button type='button' onClick={() => props.onIndex(props.index + 1)}>
        Next photo
      </button>
      <button type='button' onClick={props.onClose}>
        Close album
      </button>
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

describe('MapPhotosPanel', () => {
  it('lists the map’s photos with their country, newest first, a page at a time', () => {
    const photos = page();
    usePhotoPage.mockReturnValue(photos);
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(usePhotoPage.mock.calls[0][0]).toMatchObject({ mapId: 'map-1' });
    expect(screen.getByText('France')).toBeTruthy();
    expect(screen.getByText('No country yet')).toBeTruthy();
    expect(container.querySelector('[data-grid]').getAttribute('data-has-more')).toBe('true');
    // No "Show more photos": the next page loads as you scroll to the end (15 Dec 2026, the user's wish)
    expect(container.querySelector('[data-grid]').getAttribute('data-load-on-scroll')).toBe('true');
    expect(document.querySelector('[data-map-panel]').getAttribute('class')).toContain('lg:w-[76vw]');
    expect(screen.queryByText('Add photos')).toBeNull();
  });

  // 27 Nov 2026, the user's wish: centred and better looking than a small spinner at the top
  it('while its first page loads, fills the panel with a passport page saying so, under its buttons', () => {
    usePhotoPage.mockReturnValue(page({ photos: [], loading: true, nextCursor: null }));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onAddPhotos={() => {}} onClose={() => {}} />);
    const busy = container.querySelector('[data-panel-busy]');
    expect(busy.getAttribute('role')).toBe('status');
    expect(busy.textContent).toContain('Opening the album…');
    expect(container.querySelector('[data-grid]')).toBeNull();
    // The panel's one child stretches to its height: the buttons on top, the page below them
    expect(busy.parentElement.className).toContain('grid-rows-[auto_minmax(0,1fr)]');
    expect(busy.parentElement.parentElement.className).toContain('content-stretch');
    expect(screen.getByText('Add photos')).toBeTruthy();
  });

  // 14 Dec 2026, the user's wish: an empty album as nice as the timeline's empty page
  it('with no photos, fills the panel with a passport page, "Add photos" on it for an editor', () => {
    usePhotoPage.mockReturnValue(page({ photos: [], nextCursor: null }));
    const onAddPhotos = vi.fn();
    const { container } = render(
      <MapPhotosPanel photoSource={{ mapId: 'map-1' }} onAddPhotos={onAddPhotos} onPlay={() => {}} showMapId='map-1' onClose={() => {}} />,
    );
    expect(container.querySelector('[data-grid]')).toBeNull();
    expect(container.querySelector('[data-panel-busy]')).toBeNull();
    const heading = screen.getByText('Your album starts here');
    expect(heading.tagName).toBe('H3');
    expect(screen.getByText('A photo taken at a landmark can stamp your passport.')).toBeTruthy();
    // One "Add photos", on the page, not a row of buttons above it
    expect(container.querySelector('[data-album-actions]')).toBeNull();
    expect(screen.getAllByText('Add photos')).toHaveLength(1);
    fireEvent.click(screen.getByText('Add photos'));
    expect(onAddPhotos).toHaveBeenCalled();
    const section = heading.closest('section');
    expect(section.parentElement.className).toContain('grid-rows-[minmax(0,1fr)]');
    expect(section.parentElement.parentElement.className).toContain('content-stretch');
  });

  it('with no photos, tells a viewer what goes here, with nothing to press', () => {
    usePhotoPage.mockReturnValue(page({ photos: [], nextCursor: null }));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={() => {}} onClose={() => {}} />);
    const section = screen.getByText('No photos yet').closest('section');
    expect(section.textContent).toContain('When photos are added to this map, they show here, newest first.');
    expect(section.querySelector('ol')).toBeNull();
    expect(section.querySelector('button')).toBeNull();
    expect(container.querySelector('[data-album-actions]')).toBeNull();
  });

  it('shows why the list couldn’t load, not the empty page', () => {
    usePhotoPage.mockReturnValue(page({ photos: [], nextCursor: null, error: 'No answer from the server.' }));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onAddPhotos={() => {}} onClose={() => {}} />);
    expect(container.querySelector('[data-grid]')).not.toBeNull();
    expect(screen.queryByText('Your album starts here')).toBeNull();
  });

  it('keeps the grid, with its own spinner, while more photos load', () => {
    usePhotoPage.mockReturnValue(page({ loading: true }));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(container.querySelector('[data-panel-busy]')).toBeNull();
    expect(container.querySelector('[data-grid]')).not.toBeNull();
  });

  it('opens a photo in the album viewer and steps through it', () => {
    usePhotoPage.mockReturnValue(page());
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    fireEvent.click(screen.getByText('France'));
    expect(container.querySelector('[data-album-index]').getAttribute('data-album-index')).toBe('0');
    fireEvent.click(screen.getByText('Next photo'));
    expect(container.querySelector('[data-album-index]').getAttribute('data-album-index')).toBe('1');
    fireEvent.click(screen.getByText('Close album'));
    expect(container.querySelector('[data-album-index]')).toBeNull();
  });

  it('gives an editor "Add photos"', () => {
    usePhotoPage.mockReturnValue(page());
    const onAddPhotos = vi.fn();
    render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onAddPhotos={onAddPhotos} onClose={() => {}} />);
    fireEvent.click(screen.getByText('Add photos'));
    expect(onAddPhotos).toHaveBeenCalled();
  });

  // 24 Nov 2026, the user's wish: "Play my world" moved here from the toolbar
  it('plays the whole map’s slideshow, once there are photos to play', () => {
    usePhotoPage.mockReturnValue(page());
    const onPlay = vi.fn();
    const { unmount } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={onPlay} onClose={() => {}} />);
    fireEvent.click(screen.getByText('Play my world'));
    expect(onPlay).toHaveBeenCalled();
    unmount();
    usePhotoPage.mockReturnValue(page({ photos: [], nextCursor: null }));
    render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={onPlay} onClose={() => {}} />);
    expect(screen.queryByText('Play my world')).toBeNull();
  });

  // 25 Nov 2026: a slideshow of some of the album's photos, with its own link (editors); saved,
  // and listed under "Saved slideshows" since 27 Nov 2026, the user's wish
  it('offers its editors a slideshow to make and their saved ones, once there are photos', () => {
    usePhotoPage.mockReturnValue(page());
    const { unmount } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} showMapId='map-1' onClose={() => {}} />);
    expect(screen.getByText('Make a slideshow')).toBeTruthy();
    expect(screen.getByText('Saved slideshows')).toBeTruthy();
    unmount();
    const { unmount: again } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(screen.queryByText('Make a slideshow')).toBeNull();
    expect(screen.queryByText('Saved slideshows')).toBeNull();
    again();
    usePhotoPage.mockReturnValue(page({ photos: [], nextCursor: null }));
    render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} showMapId='map-1' onClose={() => {}} />);
    expect(screen.queryByText('Make a slideshow')).toBeNull();
    expect(screen.queryByText('Saved slideshows')).toBeNull();
  });

  it('fetches the list again when photos change elsewhere', () => {
    const photos = page();
    usePhotoPage.mockReturnValue(photos);
    const { rerender } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} photosVersion={0} onClose={() => {}} />);
    expect(photos.reload).not.toHaveBeenCalled();
    rerender(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} photosVersion={1} onClose={() => {}} />);
    expect(photos.reload).toHaveBeenCalledTimes(1);
  });
});

describe('MapPhotosPanel: its views', () => {
  beforeEach(() => sessionStorage.clear());
  const trips = [
    { id: 't2012', title: 'Vietnam 2012', startDate: '2012-03-01', endDate: '2012-03-10' },
    { id: 't2020', title: 'Vietnam and Thailand', startDate: '2020-01-02', endDate: '2020-01-15' },
  ];
  const groups = {
    total: 10,
    countries: [
      { countryCode: 'VN', count: 7, firstShotAt: '2012-03-02T09:00:00.000Z', lastShotAt: '2020-01-03T09:00:00.000Z', cover: { id: 'p1', thumbUrl: '/vn.jpg' } },
      { countryCode: 'TH', count: 2, firstShotAt: '2020-01-14T09:00:00.000Z', lastShotAt: '2020-01-14T09:00:00.000Z', cover: null },
    ],
    unplaced: { count: 1, firstShotAt: null, lastShotAt: null, cover: null },
    trips: [
      { tripId: 't2020', count: 4, cover: null },
      { tripId: 't2012', count: 3, cover: null },
    ],
    noTrip: { count: 3, cover: null },
    groups: [
      { countryCode: 'VN', tripId: 't2012', count: 3 },
      { countryCode: 'VN', tripId: 't2020', count: 2 },
      { countryCode: 'VN', tripId: null, count: 2 },
      { countryCode: 'TH', tripId: 't2020', count: 2 },
    ],
  };
  const view = (container, id) => container.querySelector(`[data-album-view="${id}"]`);

  it('shows the newest added to start with, and keeps the view chosen for the visit', () => {
    usePhotoPage.mockReturnValue(page());
    const { container, unmount } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />);
    expect([...container.querySelectorAll('[data-album-view]')].map((b) => b.textContent)).toEqual(['Newest added', 'By date taken', 'By country', 'By trip', 'Search by tag']);
    expect(view(container, 'added').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(view(container, 'taken'));
    expect(sessionStorage.getItem(ALBUM_VIEW_KEY)).toBe('taken');
    unmount();
    const again = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />);
    expect(view(again.container, 'taken').getAttribute('aria-pressed')).toBe('true');
  });

  // 15 Dec 2026, the user's wish: more room after the buttons, and a dashed rule in it
  it('parts the buttons from the photos with a dashed rule, in every view', () => {
    usePhotoPage.mockReturnValue(page());
    usePhotoGroups.mockReturnValue({ groups, loading: false, error: null });
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />);
    for (const id of ['added', 'taken', 'country', 'trip', 'tags']) {
      fireEvent.click(view(container, id));
      const rule = container.querySelector('[data-album-rule]');
      expect(rule.getAttribute('aria-hidden')).toBe('true');
      expect(rule.getAttribute('class')).toContain('border-dashed');
      // Straight after the choices, before the photos or folders
      expect(rule.previousElementSibling.querySelector('[data-album-view]')).toBeTruthy();
      const shown = container.querySelector(id === 'country' || id === 'trip' ? '[data-photo-folder]' : id === 'tags' ? '[data-album-search]' : '[data-grid]');
      expect(rule.compareDocumentPosition(shown) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    }
  });

  // 15 Dec 2026, the user's wish: "we need a search by tag button in here as well"
  it('searches by tag in its fifth view, its editors tagging, and plays what it finds', () => {
    usePhotoPage.mockReturnValue(page());
    const onPlay = vi.fn();
    const { container, unmount } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} photosVersion={3} canTag onPlay={onPlay} onClose={() => {}} />);
    fireEvent.click(view(container, 'tags'));
    expect(sessionStorage.getItem(ALBUM_VIEW_KEY)).toBe('tags');
    const search = container.querySelector('[data-album-search]');
    expect(search.getAttribute('data-album-search')).toBe('map-1');
    expect(search.getAttribute('data-can-tag')).toBe('true');
    expect(search.getAttribute('data-version')).toBe('3');
    expect(container.querySelector('[data-grid]')).toBeNull();
    fireEvent.click(screen.getByText('Play these'));
    expect(onPlay).toHaveBeenCalledWith({ source: { mapId: 'map-1', search: { tag: 'sunset' } }, title: 'sunset' });
    // "Play my world" plays the whole map, with nothing searched
    fireEvent.click(screen.getByText('Play my world'));
    expect(onPlay).toHaveBeenLastCalledWith();
    unmount();
    const viewer = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(viewer.container.querySelector('[data-album-search]').getAttribute('data-can-tag')).toBe('false');
  });

  // 16 Dec 2026, the user's wish: the album's photos need no cream frame round them
  it('shows its photos with no frame, newest added, by date taken and in a folder', () => {
    usePhotoPage.mockReturnValue(page());
    usePhotoGroups.mockReturnValue({ groups, loading: false, error: null });
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />);
    expect(container.querySelector('[data-grid]').getAttribute('data-plain')).toBe('true');
    fireEvent.click(view(container, 'taken'));
    expect(container.querySelector('[data-grid]').getAttribute('data-plain')).toBe('true');
    fireEvent.click(view(container, 'country'));
    fireEvent.click(container.querySelector('[data-photo-folder="VN"]'));
    expect(container.querySelector('[data-album-folder="VN"] [data-grid]').getAttribute('data-plain')).toBe('true');
  });

  it('lists by date taken, newest first, under each month', () => {
    usePhotoPage.mockReturnValue(page());
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    fireEvent.click(view(container, 'taken'));
    expect(usePhotoPage).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'map-1', order: 'recent' }));
    expect(container.querySelector('[data-grid][data-headed="true"]')).toBeTruthy();
    expect(container.querySelector('[data-grid]').getAttribute('data-load-on-scroll')).toBe('true');
  });

  it('opens a country’s folder, with its trips’ smaller albums', () => {
    usePhotoPage.mockReturnValue(page());
    usePhotoGroups.mockReturnValue({ groups, loading: false, error: null });
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />);
    fireEvent.click(view(container, 'country'));
    const folders = [...container.querySelectorAll('[data-photo-folder]')].map((b) => b.getAttribute('data-photo-folder'));
    expect(folders).toEqual(['TH', 'VN', 'unplaced']);
    expect(container.querySelector('[data-photo-folder="VN"]').textContent).toContain('7 photos · 2012 to 2020');
    fireEvent.click(container.querySelector('[data-photo-folder="VN"]'));
    expect(container.querySelector('[data-album-folder="VN"]')).toBeTruthy();
    expect(container.querySelector('[data-album-folder="VN"] [data-grid]').getAttribute('data-load-on-scroll')).toBe('true');
    expect(usePhotoPage).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'map-1', country: 'VN' }));
    const choices = [...container.querySelectorAll('[data-country-trip]')].map((b) => b.textContent);
    expect(choices).toEqual(['Every photo (7)', 'Vietnam 2012 (3)', 'Vietnam and Thailand (2)', 'Not on a trip (2)']);
    fireEvent.click(container.querySelector('[data-country-trip="none"]'));
    expect(usePhotoPage).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'map-1', country: 'VN', tripId: 'none' }));
    fireEvent.click(screen.getByText('All countries'));
    expect(container.querySelector('[data-photo-folder="VN"]')).toBeTruthy();
  });

  it('opens a trip’s folder, newest trip first, then the photos on no trip', () => {
    usePhotoPage.mockReturnValue(page());
    usePhotoGroups.mockReturnValue({ groups, loading: false, error: null });
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} trips={trips} onClose={() => {}} />);
    fireEvent.click(view(container, 'trip'));
    const folders = [...container.querySelectorAll('[data-photo-folder]')].map((b) => b.textContent);
    expect(folders[0]).toContain('Vietnam and Thailand');
    expect(folders[1]).toContain('Vietnam 2012');
    expect(folders[2]).toContain('Not on a trip');
    fireEvent.click(container.querySelector('[data-photo-folder="t2012"]'));
    expect(usePhotoPage).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'map-1', tripId: 't2012' }));
    expect(screen.getByText('All trips')).toBeTruthy();
  });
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
