// One of the photo album's galleries (components/photos/album/AlbumGallery.jsx; 17 Dec 2026, the
// user's redesign, with the three tools the user chose: "Build all three": sort, choose and a list).
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import AlbumGallery from '@/components/photos/album/AlbumGallery';
import { AlbumPickContext } from '@/components/photos/album/albumPick';
import usePhotoPage from '@/hooks/usePhotoPage';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import { ALBUM_LAYOUT_KEY, ALBUM_SORT_KEY, addedHeading } from '@/utils/photos/albumLayout';

vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
// Our adverts: a slot every `every` photos where the map has them, each our gift advert
vi.mock('@/hooks/useGalleryOffers', () => ({
  default: vi.fn(({ every }) => (every ? { every, cardAt: (slot) => ({ house: 'gift', founding: null, href: '/gifts', audience: 'owner', placement: 'GALLERY', slot }) } : null)),
}));
// The box it fills (useHouseSlotBox's, measured from the grid; none until a test gives one), and the kind of box last asked for
const slotBox = vi.hoisted(() => ({ current: undefined, kind: null }));
vi.mock('@/hooks/useHouseSlotBox', () => ({
  default: (list, kind) => {
    slotBox.kind = kind;
    return slotBox.current;
  },
}));
vi.mock('@/components/plans/HouseSlotCard', () => ({
  default: ({ card, fill }) => <a data-house-card={card.house} data-fill={fill ? '' : undefined} href={card.href} />,
}));
vi.mock('@/components/photos/PhotoAlbumViewer', () => ({
  default: (props) => (
    <div data-viewer={props.photos[props.index].id}>
      <button type='button' onClick={props.onClose}>
        Close the viewer
      </button>
    </div>
  ),
}));
vi.mock('@/components/shows/ShowMakerDialog', () => ({
  default: (props) => <div data-show-maker={props.startWith.map((p) => p.id).join(',')} data-title={props.defaultTitle} />,
}));
vi.mock('@/components/photos/TagPhotosDialog', () => ({
  default: (props) => (
    <div data-tagger={props.startWith.map((p) => p.id).join(',')}>
      <button type='button' onClick={() => props.onDone({ tags: [{ tag: 'sunset', count: 2 }] })}>
        Save the tags
      </button>
    </div>
  ),
}));

const today = new Date().toISOString();
const photos = [
  { id: 'p1', kind: 'PHOTO', countryCode: 'FR', thumbUrl: '/p1.jpg', addedAt: today, takenAt: '2024-02-03' },
  { id: 'p2', kind: 'PHOTO', countryCode: 'IT', thumbUrl: '/p2.jpg', addedAt: today, takenAt: '2023-07-01' },
  { id: 'p3', kind: 'PHOTO', countryCode: null, thumbUrl: '/p3.jpg', addedAt: '2020-03-01T10:00:00Z', takenAt: null },
];
const page = (overrides = {}) => ({ photos, loading: false, error: null, nextCursor: null, loadMore: vi.fn(), reload: vi.fn(), ...overrides });
const filters = { mapId: 'm1', limit: 60, display: true };

beforeEach(() => {
  sessionStorage.clear();
  usePhotoPage.mockReturnValue(page());
});

const tile = (id) => document.querySelector(`[data-album-photo="${id}"]`);
const openSort = () => fireEvent.click(screen.getByRole('button', { name: /^Sort: / }));

describe('AlbumGallery', () => {
  it('shows its photos as tiles, where each was taken along its foot, under headings where asked', () => {
    const { container } = render(
      <AlbumGallery filters={filters} sortKind='added' headingFor={(sort, now) => (photo) => addedHeading(photo, now)} caption={(photo) => photo.countryCode ?? 'None'} />,
    );
    expect(usePhotoPage).toHaveBeenLastCalledWith(filters);
    expect([...container.querySelectorAll('[data-photo-heading]')].map((s) => s.getAttribute('data-photo-heading'))).toEqual(['Today', 'March 2020']);
    expect(tile('p1').querySelector('[data-album-caption]').textContent).toBe('FR');
    // How many, where the gallery has no name
    expect(container.querySelector('[data-album-note]').textContent).toBe('3 photos');
  });

  it('sorts as chosen, the list asked for in that order, and keeps it for the visit', () => {
    render(<AlbumGallery filters={filters} sortKind='added' />);
    openSort();
    expect([...document.querySelectorAll('[data-album-menu-item]')].map((b) => b.textContent)).toEqual(['Newest added first', 'Oldest added first']);
    fireEvent.click(screen.getByRole('button', { name: 'Oldest added first' }));
    expect(usePhotoPage).toHaveBeenLastCalledWith({ ...filters, order: 'firstAdded' });
    expect(JSON.parse(sessionStorage.getItem(ALBUM_SORT_KEY))).toEqual({ added: 'addedOldest' });
    expect(screen.getByRole('button', { name: 'Sort: Oldest added first' })).toBeTruthy();
  });

  it('shows the photos as a list, each its name, place and day', () => {
    const { container } = render(<AlbumGallery filters={filters} sortKind='taken' caption={(photo) => (photo.countryCode === 'FR' ? 'France' : null)} />);
    fireEvent.click(screen.getByRole('button', { name: 'A list' }));
    expect(container.querySelector('[data-album-layout]').getAttribute('data-album-layout')).toBe('list');
    expect(sessionStorage.getItem(ALBUM_LAYOUT_KEY)).toBe('list');
    expect(tile('p1').textContent).toContain('France');
    expect(tile('p1').textContent).toContain('Taken 3 Feb 2024');
    fireEvent.click(screen.getByRole('button', { name: 'Tiles' }));
    expect(sessionStorage.getItem(ALBUM_LAYOUT_KEY)).toBe('grid');
  });

  it('opens a photo in the album’s viewer', () => {
    render(<AlbumGallery filters={filters} />);
    fireEvent.click(tile('p2'));
    expect(document.querySelector('[data-viewer]').getAttribute('data-viewer')).toBe('p2');
    fireEvent.click(screen.getByText('Close the viewer'));
    expect(document.querySelector('[data-viewer]')).toBeNull();
  });

  // The album's "Unplaced photos" (2 Jan 2027, the browser test run's finding 16): in the map's viewer, where Edit places it
  it('opens a photo where it’s told to instead, and still chooses photos', () => {
    const onOpen = vi.fn();
    render(<AlbumGallery filters={filters} onOpen={onOpen} onPlay={vi.fn()} />);
    fireEvent.click(tile('p3'));
    expect(onOpen).toHaveBeenCalledWith(photos[2]);
    expect(document.querySelector('[data-viewer]')).toBeNull();
    fireEvent.click(document.querySelector('[data-album-select]'));
    fireEvent.click(tile('p1'));
    expect(onOpen).toHaveBeenCalledTimes(1);
  });

  it('chooses photos, then plays them', () => {
    const onPlay = vi.fn();
    render(<AlbumGallery filters={filters} onPlay={onPlay} playTitle='France' />);
    fireEvent.click(screen.getByRole('button', { name: 'Choose photos' }));
    expect(screen.getByText('Press photos to choose them')).toBeTruthy();
    // A press chooses it now, opening nothing
    fireEvent.click(tile('p3'));
    fireEvent.click(tile('p1'));
    expect(document.querySelector('[data-viewer]')).toBeNull();
    expect(tile('p1').getAttribute('aria-pressed')).toBe('true');
    expect(tile('p2').getAttribute('aria-pressed')).toBe('false');
    expect(screen.getByText('2 chosen')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Play these' }));
    // In the album's order, with where they came from
    expect(onPlay).toHaveBeenCalledWith({ source: { ...filters, photos: [photos[0], photos[2]] }, title: 'France' });
    fireEvent.click(screen.getByRole('button', { name: 'Clear' }));
    expect(screen.getByText('Press photos to choose them')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Choose all' }));
    expect(screen.getByText('3 chosen')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Done' }));
    expect(tile('p1').hasAttribute('aria-pressed')).toBe(false);
  });

  it('makes a slideshow of the photos chosen, for the map’s editors', async () => {
    render(<AlbumGallery filters={filters} showMapId='m1' title='Italy' />);
    fireEvent.click(screen.getByRole('button', { name: 'Choose photos' }));
    fireEvent.click(tile('p2'));
    expect(screen.queryByRole('button', { name: 'Tag them' })).toBeNull();
    await act(async () => fireEvent.click(screen.getByRole('button', { name: 'Make a slideshow' })));
    const maker = await vi.waitFor(() => {
      const found = document.querySelector('[data-show-maker]');
      if (!found) throw new Error('not yet');
      return found;
    });
    expect(maker.getAttribute('data-show-maker')).toBe('p2');
    expect(maker.getAttribute('data-title')).toBe('Italy');
  });

  it('tags the photos chosen, for its editors, then stops choosing', async () => {
    const onTagged = vi.fn();
    render(<AlbumGallery filters={filters} canTag onTagged={onTagged} />);
    fireEvent.click(screen.getByRole('button', { name: 'Choose photos' }));
    fireEvent.click(tile('p1'));
    fireEvent.click(tile('p2'));
    expect(screen.queryByRole('button', { name: 'Make a slideshow' })).toBeNull();
    await act(async () => fireEvent.click(screen.getByRole('button', { name: 'Tag them' })));
    const tagger = await vi.waitFor(() => {
      const found = document.querySelector('[data-tagger]');
      if (!found) throw new Error('not yet');
      return found;
    });
    expect(tagger.getAttribute('data-tagger')).toBe('p1,p2');
    fireEvent.click(screen.getByText('Save the tags'));
    expect(onTagged).toHaveBeenCalledWith({ tags: [{ tag: 'sunset', count: 2 }] });
    expect(document.querySelector('[data-album-selection]')).toBeNull();
  });

  // 19 Dec 2026, the user's report: the photos' right side sat a little inside the bar above them.
  // The room either side (for the focus ring) reaches out past the bar's edges, the same both sides
  it('lets the room either side of its photos reach out past the bar’s edges, so they line up with it', () => {
    const { container } = render(<AlbumGallery filters={filters} />);
    const classes = container.querySelector('[data-album-scroll]').className.split(' ');
    expect(classes).toEqual(expect.arrayContaining(['-mx-1', 'px-1']));
    expect(classes).not.toContain('pr-1');
    // 22 Dec 2026, the user's wish: where there's a scrollbar, room before it on the right
    expect(classes).toContain('pointer-fine:pr-3');
  });

  it('fills its room with the loading page, then its empty page with no photos', () => {
    usePhotoPage.mockReturnValue(page({ photos: [], loading: true }));
    const { container, rerender } = render(<AlbumGallery filters={filters} />);
    expect(container.querySelector('[data-album-scroll] [data-panel-busy]')).not.toBeNull();
    usePhotoPage.mockReturnValue(page({ photos: [] }));
    rerender(<AlbumGallery filters={filters} />);
    expect(container.querySelector('[data-album-scroll] [data-album-empty]')).not.toBeNull();
  });

  it('loads its next photos under the ones shown with the album’s own loading stamp, never a plain spinner', () => {
    usePhotoPage.mockReturnValue(page({ loading: true, nextCursor: 'c2' }));
    const { container } = render(<AlbumGallery filters={filters} />);
    const more = container.querySelector('[data-album-scroll] [data-album-more-loading]');
    expect(more).not.toBeNull();
    expect(more.getAttribute('role')).toBe('status');
    expect(more.querySelector('[data-busy-ring]')).not.toBeNull();
    expect(more.textContent).toBe('Loading more photos…');
    expect(container.querySelectorAll('[data-album-photo]').length).toBe(photos.length);
    expect(container.querySelector('[data-album-scroll] [data-panel-busy]')).toBeNull();
  });

  it('names itself with a way back, and fetches its list again when told', () => {
    const onBack = vi.fn();
    const reload = vi.fn();
    usePhotoPage.mockReturnValue(page({ reload }));
    const { rerender, container } = render(<AlbumGallery filters={filters} title='February 2024' sub='3 photos' back={{ label: 'Every photo', onBack }} />);
    expect(container.querySelector('[data-album-title]').textContent).toBe('February 2024');
    expect(container.querySelector('[data-album-note]')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Every photo' }));
    expect(onBack).toHaveBeenCalled();
    rerender(<AlbumGallery filters={filters} title='February 2024' version={1} back={{ label: 'Every photo', onBack }} />);
    expect(reload).toHaveBeenCalledTimes(1);
  });

  it('says why a page couldn’t load, and offers more when the browser can’t watch the end', () => {
    const loadMore = vi.fn();
    usePhotoPage.mockReturnValue(page({ error: 'The photos could not be loaded.', nextCursor: 'c2', loadMore }));
    render(<AlbumGallery filters={filters} />);
    expect(screen.getByRole('alert').textContent).toBe('The photos could not be loaded.');
    const more = screen.getByRole('button', { name: /Try again|Show more photos/ });
    fireEvent.click(more);
    expect(loadMore).toHaveBeenCalled();
  });

  // The album opened to choose a form's photos (AlbumPickerDialog; 18 Dec 2026, the user's wish)
  it('in the album opened to choose photos, is always choosing, the choice the dialog’s, and opens nothing', () => {
    const toggle = vi.fn();
    const pick = { isChosen: (id) => id === 'p2', toggle };
    const { container } = render(
      <AlbumPickContext.Provider value={pick}>
        <AlbumGallery filters={filters} onPlay={vi.fn()} canTag showMapId='m1' />
      </AlbumPickContext.Provider>,
    );
    expect(tile('p1').getAttribute('aria-pressed')).toBe('false');
    expect(tile('p2').getAttribute('aria-pressed')).toBe('true');
    expect(tile('p1').getAttribute('aria-label')).toMatch(/^Choose /);
    // No button to start or stop choosing, and none of the album's own things to do with them
    expect(screen.queryByRole('button', { name: 'Choose photos' })).toBeNull();
    expect(container.querySelector('[data-album-selection]')).toBeNull();
    fireEvent.click(tile('p1'));
    expect(toggle).toHaveBeenCalledWith(photos[0]);
    expect(container.querySelector('[data-viewer]')).toBeNull();
  });
});

// 29 Dec 2026, the user's wish: the album "like the other galleries" (docs/adverts/PLACEMENTS.md)
describe('AlbumGallery adverts', () => {
  const many = Array.from({ length: 5 }, (_, i) => ({ id: `a${i + 1}`, kind: 'PHOTO', countryCode: 'FR', thumbUrl: `/a${i + 1}.jpg`, addedAt: i < 3 ? today : '2020-03-01T10:00:00Z', takenAt: null }));
  const ADVERTS = { every: 2, slotKey: 'map:m1:album', mapId: 'm1' };
  const slots = (root = document) => [...root.querySelectorAll('li[data-offer-slot]')];
  const before = (slot) => slot.previousElementSibling.querySelector('[data-album-photo]').getAttribute('data-album-photo');

  beforeEach(() => {
    usePhotoPage.mockReturnValue(page({ photos: many }));
    slotBox.current = { span: 3, full: false, rows: 4, height: 599 };
  });

  it('puts our advert after every so many photos, filling the album’s box, for the map’s adverts', () => {
    render(<AlbumGallery filters={filters} adverts={ADVERTS} />);
    expect(useGalleryOffers).toHaveBeenLastCalledWith(expect.objectContaining({ every: 2, slotKey: 'map:m1:album', mapId: 'm1', fill: true }));
    const shown = slots();
    expect(shown.map((li) => li.getAttribute('data-offer-slot'))).toEqual(['0', '1']);
    expect(shown[0].getAttribute('data-house-slot')).toBe('album');
    expect(shown[0].style.gridColumn).toBe('1 / span 3');
    expect(shown[0].style.gridRow).toBe('span 4');
    expect(shown[0].style.height).toBe('599px');
    expect(shown[0].querySelector('[data-house-card="gift"]').hasAttribute('data-fill')).toBe(true);
    // After the second photo and the fourth
    expect(shown[0].previousElementSibling.querySelector('[data-album-photo]').getAttribute('data-album-photo')).toBe('a2');
    expect(shown[1].previousElementSibling.querySelector('[data-album-photo]').getAttribute('data-album-photo')).toBe('a4');
  });

  it('counts along the whole gallery under its headings', () => {
    const { container } = render(<AlbumGallery filters={filters} sortKind='added' headingFor={(sort, now) => (photo) => addedHeading(photo, now)} adverts={ADVERTS} />);
    const sections = [...container.querySelectorAll('[data-photo-heading]')];
    expect(sections.map((s) => s.getAttribute('data-photo-heading'))).toEqual(['Today', 'March 2020']);
    // Today: a1, a2, the advert, a3; March 2020: a4, the advert, a5
    expect(slots(sections[0])).toHaveLength(1);
    expect(slots(sections[1])).toHaveLength(1);
    expect(slots(sections[1])[0].previousElementSibling.querySelector('[data-album-photo]').getAttribute('data-album-photo')).toBe('a4');
  });

  it('puts the advert at the end of its photo’s row, so it starts a row (three across here)', () => {
    slotBox.current = { span: 3, full: true, rows: 4, height: 576, cols: 3 };
    render(<AlbumGallery filters={filters} adverts={ADVERTS} />);
    // Due after a2 (the 2nd of the first row), so after a3; after a4 (the 1st of the second), so after a5, its last
    const shown = slots();
    expect(shown.map((li) => li.previousElementSibling.querySelector('[data-album-photo]').getAttribute('data-album-photo'))).toEqual(['a3', 'a5']);
  });

  // 29 Dec 2026, the user: adverts never one under another
  it('counts the next advert from after the photos beside the last', () => {
    const twelve = Array.from({ length: 12 }, (_, i) => ({ id: `b${i + 1}`, kind: 'PHOTO', countryCode: 'FR', thumbUrl: `/b${i + 1}.jpg`, addedAt: today, takenAt: null }));
    usePhotoPage.mockReturnValue(page({ photos: twelve }));
    // Two across, our advert one of them and two rows tall: two photos beside it
    slotBox.current = { span: 1, full: false, rows: 2, height: 300, cols: 2 };
    render(<AlbumGallery filters={filters} adverts={ADVERTS} />);
    expect(slots().map(before)).toEqual(['b2', 'b6', 'b10']);
  });

  it('shows none while choosing photos, none without the map’s adverts, and none where the album has no box', () => {
    const { unmount } = render(<AlbumGallery filters={filters} adverts={ADVERTS} />);
    fireEvent.click(screen.getByRole('button', { name: 'Choose photos' }));
    expect(slots()).toHaveLength(0);
    unmount();
    const none = render(<AlbumGallery filters={filters} />);
    expect(useGalleryOffers).toHaveBeenLastCalledWith(expect.objectContaining({ every: null }));
    expect(slots()).toHaveLength(0);
    none.unmount();
    slotBox.current = null;
    render(<AlbumGallery filters={filters} adverts={ADVERTS} />);
    expect(slots()).toHaveLength(0);
    expect(document.querySelectorAll('[data-album-photo]')).toHaveLength(5);
  });

  // 30 Dec 2026, the user's wish: as a list, "one as wide and tall as a list item"
  it('as a list, asks for a list item\'s box and fills it, the full width and one row tall', () => {
    render(<AlbumGallery filters={filters} adverts={ADVERTS} />);
    expect(slotBox.kind).toBe('album');
    slotBox.current = { span: 1, full: true, rows: 1, height: 90, cols: 1 };
    fireEvent.click(screen.getByRole('button', { name: 'A list' }));
    expect(slotBox.kind).toBe('list');
    const shown = slots();
    expect(shown.map(before)).toEqual(['a2', 'a4']);
    expect(shown[0].getAttribute('data-house-slot')).toBe('list');
    expect(shown[0].style.gridColumn).toBe('1 / span 1');
    expect(shown[0].style.gridRow).toBe('');
    expect(shown[0].style.height).toBe('90px');
    expect(shown[0].querySelector('[data-house-card="gift"]').hasAttribute('data-fill')).toBe(true);
  });
});
