import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import MapPhotosPanel from '@/components/map/MapPhotosPanel';
import usePhotoPage from '@/hooks/usePhotoPage';
import usePhotoGroups from '@/hooks/usePhotoGroups';
import usePhotoTags from '@/hooks/usePhotoTags';
import useMediaQuery from '@/hooks/useMediaQuery';
import { ALBUM_VIEW_KEY } from '@/utils/photos/photoFolders';

// The photo album (17 Dec 2026, the user's redesign): its header, the five views and what it
// hands each. Each part has tests of its own (tests/unit/components/photos/album/): stand-ins
// here show what they got.

vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoGroups', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoTags', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useMediaQuery', () => ({ default: vi.fn(() => false) }));

vi.mock('@/components/photos/album/AlbumSearchBox', () => ({
  default: (props) => (
    <div data-stub-search={props.placeholder}>
      <button type='button' onClick={() => props.onChoose({ kind: 'tag', value: 'sunset', label: 'sunset' })}>
        Choose sunset
      </button>
    </div>
  ),
}));
vi.mock('@/components/photos/album/AlbumActions', () => ({
  default: (props) => (
    <div data-stub-actions data-whose={String(props.whose)} data-labelled={String(props.labelled)} data-small={String(props.small)} data-can-play={String(props.canPlay)} data-show-map={props.showMapId ?? ''} data-add={String(Boolean(props.onAddPhotos))}>
      {props.canPlay ? (
        <button type='button' onClick={() => props.onPlay()}>
          Play my world
        </button>
      ) : null}
    </div>
  ),
}));
const galleryProps = (props) => ({
  'data-show-map': props.showMapId ?? '',
  'data-can-tag': String(props.canTag),
  'data-tags': (props.tags ?? []).map((t) => t.tag).join(','),
  'data-version': props.version,
});
vi.mock('@/components/photos/album/AlbumGallery', () => ({
  default: (props) => (
    <div data-stub-gallery={props.sortKind} data-title={props.title ?? ''} data-sub={props.sub ?? ''} data-note={props.note ?? ''} data-filters={JSON.stringify(props.filters)} {...galleryProps(props)}>
      {props.headingFor ? <span data-heading-today>{props.headingFor('addedNewest', new Date())({ addedAt: new Date().toISOString() })}</span> : null}
      {props.beforeGrid ?? null}
      {props.onOpen ? (
        <button type='button' onClick={() => props.onOpen({ id: 'p2', countryCode: null })}>
          Open a photo
        </button>
      ) : null}
    </div>
  ),
}));
vi.mock('@/components/photos/album/AlbumDateView', () => ({
  default: (props) => <div data-stub-date data-total={props.total ?? ''} data-phone={String(props.onPhone)} {...galleryProps(props.gallery)} />,
}));
vi.mock('@/components/photos/album/AlbumFolderView', () => ({
  default: (props) => <div data-stub-folders={props.kind} data-trips={props.trips.length} data-editor={String(props.editor)} {...galleryProps(props.gallery)} />,
}));
vi.mock('@/components/photos/album/AlbumTagView', () => ({
  default: (props) => (
    <div data-stub-tags data-filters={props.filters.map((f) => f.value).join(',')} data-can-tag={String(props.canTag)} data-version={props.version}>
      <button type='button' onClick={() => props.onTagsChanged({ tags: [{ tag: 'dusk', count: 2 }] }, { renamed: 'dusk' })}>
        Rename to dusk
      </button>
      <button type='button' onClick={() => props.onTagsChanged({ tags: [] }, { removed: true })}>
        Delete the tag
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
  nextCursor: null,
  loadMore: vi.fn(),
  reload: vi.fn(),
  ...overrides,
});
const setTags = vi.fn();

beforeEach(() => {
  sessionStorage.clear();
  usePhotoPage.mockReturnValue(page());
  usePhotoGroups.mockReturnValue({ groups: { total: 16, countries: [], trips: [], groups: [], months: [] }, loading: false, error: null });
  usePhotoTags.mockReturnValue({ tags: [{ tag: 'sunset', count: 3 }], loading: false, error: null, setTags });
  useMediaQuery.mockReturnValue(false);
  setTags.mockClear();
});

const chooseView = (container, label) => {
  const select = container.querySelector('[data-album-view-select] select');
  const option = [...select.options].find((o) => o.textContent === label);
  fireEvent.change(select, { target: { value: option.value } });
};

describe('MapPhotosPanel: its header', () => {
  it('is the photo album, with the five ways to see it in a dropdown, newest added to start with', () => {
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(screen.getByRole('heading', { name: 'Photo album' })).toBeTruthy();
    const select = container.querySelector('[data-album-view-select] select');
    expect(select.getAttribute('aria-label')).toBe('Show the photos');
    expect([...select.options].map((o) => o.textContent)).toEqual(['Newest added', 'By date taken', 'By country', 'By trip', 'Search by tag']);
    expect(select.value).toBe('added');
    // No heading saying "Newest added" over the photos (the user: the dropdown says it)
    expect(container.querySelector('[data-stub-gallery]').getAttribute('data-title')).toBe('');
  });

  it('puts the dropdown and the search on the header’s row where it has room, with the buttons’ words where there’s more', () => {
    useMediaQuery.mockImplementation((query) => query.includes('1280px') || query.includes('1536px'));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={() => {}} onAddPhotos={() => {}} showMapId='map-1' onClose={() => {}} />);
    const header = container.querySelector('header [data-album-header]');
    expect(header.querySelector('[data-album-view-select]')).not.toBeNull();
    expect(header.querySelector('[data-stub-search]').getAttribute('data-stub-search')).toBe('Search photos…');
    expect(header.querySelector('[data-stub-actions]').getAttribute('data-labelled')).toBe('true');
    expect(container.querySelector('[data-album-controls]')).toBeNull();
    // The header's actions take the row's room, the title its own
    expect(container.querySelector('header').className).toContain('grid-cols-[auto_minmax(0,1fr)_auto]');
  });

  it('with less room, round buttons on the header and the dropdown and search on a row of their own', () => {
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={() => {}} onClose={() => {}} />);
    expect(container.querySelector('[data-album-header]')).toBeNull();
    expect(container.querySelector('header [data-stub-actions]').getAttribute('data-labelled')).toBe('false');
    const controls = container.querySelector('[data-album-body] [data-album-controls]');
    expect(controls.querySelector('[data-album-view-select]')).not.toBeNull();
    expect(controls.querySelector('[data-stub-search]')).not.toBeNull();
  });

  it('on a phone, small round buttons, a smaller title and a shorter word in the search', () => {
    useMediaQuery.mockImplementation((query) => query.includes('max-width') || query.includes('max-height'));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={() => {}} onClose={() => {}} />);
    expect(container.querySelector('[data-stub-actions]').getAttribute('data-small')).toBe('true');
    expect(container.querySelector('[data-stub-search]').getAttribute('data-stub-search')).toBe('Search…');
    expect(screen.getByRole('heading', { name: 'Photo album' }).className).toContain('phone:text-xl');
    // The whole screen, square-cornered (29 Dec 2026, the user's wish)
    expect(container.querySelector('[data-map-panel]').className.split(' ')).toContain('phone:rounded-none');
  });

  it('plays the whole map and offers slideshows to its editors, once there are photos; an editor adds photos', () => {
    const onPlay = vi.fn();
    const { container, unmount } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={onPlay} onAddPhotos={() => {}} showMapId='map-1' onClose={() => {}} />);
    const actions = container.querySelector('[data-stub-actions]');
    expect(actions.getAttribute('data-can-play')).toBe('true');
    expect(actions.getAttribute('data-show-map')).toBe('map-1');
    expect(actions.getAttribute('data-add')).toBe('true');
    fireEvent.click(screen.getByText('Play my world'));
    expect(onPlay).toHaveBeenCalledWith();
    unmount();

    // A viewer: nothing to add, no slideshows to make
    const viewer = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={onPlay} onClose={() => {}} />);
    expect(viewer.container.querySelector('[data-stub-actions]').getAttribute('data-show-map')).toBe('');
    expect(viewer.container.querySelector('[data-stub-actions]').getAttribute('data-add')).toBe('false');
    viewer.unmount();

    // A visitor plays the owner's world (2 Jan 2027, the browser test run's finding 38)
    const visitor = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlay={onPlay} whose='Riley' onClose={() => {}} />);
    expect(visitor.container.querySelector('[data-stub-actions]').getAttribute('data-whose')).toBe('Riley');
  });
});

describe('MapPhotosPanel: before there are photos', () => {
  it('while its first page loads, fills the panel with the album’s loading page', () => {
    usePhotoPage.mockReturnValue(page({ photos: [], loading: true }));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(container.querySelector('[data-panel-busy]')).not.toBeNull();
    expect(screen.getByText('Opening the album…')).toBeTruthy();
    expect(container.querySelector('[data-album-body]')).toBeNull();
    // The folders and tags wait until there's an album
    expect(usePhotoGroups).toHaveBeenLastCalledWith(expect.objectContaining({ enabled: false }));
    expect(usePhotoTags).toHaveBeenLastCalledWith(expect.objectContaining({ enabled: false }));
  });

  it('with no photos, fills the panel with its empty page, "Add photos" on it for an editor', () => {
    usePhotoPage.mockReturnValue(page({ photos: [] }));
    const onAddPhotos = vi.fn();
    render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onAddPhotos={onAddPhotos} onClose={() => {}} />);
    expect(screen.getByText('Your album starts here')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Add photos' }));
    expect(onAddPhotos).toHaveBeenCalled();
  });

  it('with no photos, tells a viewer what goes here, with nothing to press', () => {
    usePhotoPage.mockReturnValue(page({ photos: [] }));
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(screen.getByText('No photos yet')).toBeTruthy();
    expect(container.querySelector('[data-stub-actions]')).toBeNull();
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
  it('shows the newest added, under "Today" and the rest, with how many photos the map has', () => {
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} canTag showMapId='map-1' onPlay={() => {}} onClose={() => {}} />);
    const gallery = container.querySelector('[data-stub-gallery]');
    expect(gallery.getAttribute('data-stub-gallery')).toBe('added');
    expect(gallery.getAttribute('data-note')).toBe('16 photos');
    expect(JSON.parse(gallery.getAttribute('data-filters'))).toEqual({ mapId: 'map-1', limit: 60, display: true });
    expect(gallery.querySelector('[data-heading-today]').textContent).toBe('Today');
    // What every gallery gets: the tags, tagging, the slideshow maker
    expect(gallery.getAttribute('data-can-tag')).toBe('true');
    expect(gallery.getAttribute('data-tags')).toBe('sunset');
    expect(gallery.getAttribute('data-show-map')).toBe('map-1');
  });

  it('changes the view from the dropdown, and keeps it for the visit', () => {
    const trips = [{ id: 't1', title: 'Italian summer' }];
    const { container, unmount } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} trips={trips} onAddPhotos={() => {}} onClose={() => {}} />);
    chooseView(container, 'By date taken');
    expect(container.querySelector('[data-stub-date]').getAttribute('data-total')).toBe('16');
    expect(container.querySelector('[data-album-body]').getAttribute('data-album-view')).toBe('taken');
    chooseView(container, 'By country');
    expect(container.querySelector('[data-stub-folders]').getAttribute('data-stub-folders')).toBe('country');
    chooseView(container, 'By trip');
    const folders = container.querySelector('[data-stub-folders]');
    expect(folders.getAttribute('data-stub-folders')).toBe('trip');
    expect(folders.getAttribute('data-trips')).toBe('1');
    expect(folders.getAttribute('data-editor')).toBe('true');
    expect(sessionStorage.getItem(ALBUM_VIEW_KEY)).toBe('trip');
    unmount();

    const again = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(again.container.querySelector('[data-album-view-select] select').value).toBe('trip');
    expect(again.container.querySelector('[data-stub-folders]')).not.toBeNull();
  });

  it('opens "Search by tag" with what was chosen in the search', () => {
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} canTag onClose={() => {}} />);
    fireEvent.click(screen.getByText('Choose sunset'));
    expect(container.querySelector('[data-album-view-select] select').value).toBe('tags');
    expect(container.querySelector('[data-stub-tags]').getAttribute('data-filters')).toBe('sunset');
    expect(container.querySelector('[data-stub-tags]').getAttribute('data-can-tag')).toBe('true');
  });

  it('follows a tag renamed or deleted, and fetches the lists on screen again', () => {
    sessionStorage.setItem(ALBUM_VIEW_KEY, 'tags');
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} canTag onClose={() => {}} />);
    fireEvent.click(screen.getByText('Choose sunset'));
    const tagView = () => container.querySelector('[data-stub-tags]');
    expect(tagView().getAttribute('data-version')).toBe('0');
    act(() => fireEvent.click(screen.getByText('Rename to dusk')));
    expect(setTags).toHaveBeenCalledWith([{ tag: 'dusk', count: 2 }]);
    expect(tagView().getAttribute('data-filters')).toBe('dusk');
    expect(tagView().getAttribute('data-version')).toBe('1');
    act(() => fireEvent.click(screen.getByText('Delete the tag')));
    expect(tagView().getAttribute('data-filters')).toBe('');
    expect(tagView().getAttribute('data-version')).toBe('2');
  });

  // 2 Jan 2027, the browser test run's finding 16 (the user: "add a section on the album for unplaced")
  describe('its "Unplaced photos"', () => {
    const withUnplaced = (unplaced) =>
      usePhotoGroups.mockReturnValue({ groups: { total: 16, countries: [], trips: [], groups: [], months: [], unplaced }, loading: false, error: null });
    const options = (container) => [...container.querySelector('[data-album-view-select] select').options].map((o) => o.textContent);

    it('is last in the dropdown with its count, for an editor, and opens a photo where Edit places it', () => {
      withUnplaced({ count: 3, cover: null });
      const place = vi.fn();
      const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlacePhoto={place} onClose={() => {}} />);
      expect(options(container)).toEqual(['Newest added', 'By date taken', 'By country', 'By trip', 'Search by tag', 'Unplaced photos (3)']);
      chooseView(container, 'Unplaced photos (3)');
      expect(container.querySelector('[data-album-body]').getAttribute('data-album-view')).toBe('unplaced');
      const gallery = container.querySelector('[data-album-unplaced] [data-stub-gallery]');
      expect(gallery.getAttribute('data-stub-gallery')).toBe('gallery');
      expect(gallery.getAttribute('data-title')).toBe('Unplaced photos');
      expect(gallery.getAttribute('data-sub')).toBe('3 photos');
      expect(JSON.parse(gallery.getAttribute('data-filters'))).toEqual({ mapId: 'map-1', limit: 60, display: true, unplaced: true });
      expect(container.querySelector('[data-album-unplaced-how]').textContent).toContain('Open one and choose Edit to give it a country.');
      fireEvent.click(screen.getByText('Open a photo'));
      expect(place).toHaveBeenCalledWith({ id: 'p2', countryCode: null });
      expect(sessionStorage.getItem(ALBUM_VIEW_KEY)).toBe('unplaced');
    });

    it('isn’t there with none, nor for someone who can’t place them; kept, it gives way to the newest added', () => {
      const place = vi.fn();
      const none = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlacePhoto={place} onClose={() => {}} />);
      expect(options(none.container)).not.toContain('Unplaced photos');
      none.unmount();

      withUnplaced({ count: 3, cover: null });
      const viewer = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
      expect(options(viewer.container)).toHaveLength(5);
      viewer.unmount();

      // Kept for the visit, then every photo placed: the newest added shows, and the choice stays kept
      sessionStorage.setItem(ALBUM_VIEW_KEY, 'unplaced');
      withUnplaced(null);
      const placed = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlacePhoto={place} onClose={() => {}} />);
      expect(placed.container.querySelector('[data-album-view-select] select').value).toBe('added');
      expect(placed.container.querySelector('[data-stub-gallery]').getAttribute('data-stub-gallery')).toBe('added');
      expect(placed.container.querySelector('[data-album-unplaced]')).toBeNull();
    });

    it('opened on it while the folders come, stays on it', () => {
      sessionStorage.setItem(ALBUM_VIEW_KEY, 'unplaced');
      usePhotoGroups.mockReturnValue({ groups: null, loading: true, error: null });
      const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onPlacePhoto={vi.fn()} onClose={() => {}} />);
      expect(container.querySelector('[data-album-view-select] select').value).toBe('unplaced');
      expect(options(container).at(-1)).toBe('Unplaced photos');
      expect(container.querySelector('[data-album-unplaced] [data-stub-gallery]').getAttribute('data-sub')).toBe('');
    });
  });

  it('is always the whole height the map gives it, whatever it shows', () => {
    const { container } = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(container.querySelector('[data-map-panel]').className).toContain('nophone:h-full');
    usePhotoPage.mockReturnValue(page({ photos: [] }));
    const empty = render(<MapPhotosPanel photoSource={{ mapId: 'map-1' }} onClose={() => {}} />);
    expect(empty.container.querySelector('[data-map-panel]').className).toContain('nophone:h-full');
  });
});
