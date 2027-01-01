// The photo album's parts (17 Dec 2026, the user's redesign): its search (AlbumSearchBox), its
// buttons (AlbumActions) and their menu (AlbumMenu), the list down its side (AlbumSidebar), its
// albums as cards (AlbumFolderCards) and a photo's tile (AlbumPhotoTile).
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import AlbumSearchBox from '@/components/photos/album/AlbumSearchBox';
import AlbumActions from '@/components/photos/album/AlbumActions';
import AlbumMenu from '@/components/photos/album/AlbumMenu';
import AlbumSidebar from '@/components/photos/album/AlbumSidebar';
import AlbumFolderCards from '@/components/photos/album/AlbumFolderCards';
import AlbumPhotoTile from '@/components/photos/album/AlbumPhotoTile';
import AlbumPhotoRow, { AlbumRowHeadings } from '@/components/photos/album/AlbumPhotoRow';
import usePhotoSearchResults from '@/hooks/usePhotoSearchResults';

vi.mock('@/hooks/usePhotoSearchResults', () => ({ default: vi.fn() }));
vi.mock('@/components/shows/ShowMakerDialog', () => ({ default: (props) => <div data-show-maker={props.mapId} data-source={JSON.stringify(props.source)} /> }));
vi.mock('@/components/shows/SavedShowsDialog', () => ({ default: (props) => <div data-saved-shows={props.mapId} /> }));

const results = [
  { kind: 'tag', value: 'sunset', label: 'sunset', count: 3 },
  { kind: 'country', value: 'IT', label: 'Italy', count: 5 },
];

beforeEach(() => {
  usePhotoSearchResults.mockReturnValue({ text: '', results: [], loading: false, error: null });
});

describe('AlbumSearchBox', () => {
  const box = () => screen.getByRole('searchbox', { name: 'Search the photos' });

  it('is a search, its results under it as they’re typed, by kind with their counts', () => {
    usePhotoSearchResults.mockReturnValue({ text: 'su', results, loading: false, error: null });
    render(<AlbumSearchBox source={{ mapId: 'm1' }} onChoose={vi.fn()} />);
    expect(screen.getByRole('search', { name: 'Photo search' })).toBeTruthy();
    expect(box().getAttribute('placeholder')).toBe('Search photos…');
    expect(document.querySelector('[data-search-results]')).toBeNull();
    fireEvent.change(box(), { target: { value: 'su' } });
    expect(usePhotoSearchResults).toHaveBeenLastCalledWith({ mapId: 'm1' }, 'su');
    expect(box().getAttribute('aria-expanded')).toBe('true');
    const found = [...document.querySelectorAll('[data-search-result]')];
    expect(found.map((b) => b.getAttribute('data-search-result'))).toEqual(['tag:sunset', 'country:IT']);
    expect(found[1].textContent).toBe('Italy5 photos');
  });

  it('chooses a result, or the first with Enter, and empties the box', () => {
    usePhotoSearchResults.mockReturnValue({ text: 'it', results, loading: false, error: null });
    const onChoose = vi.fn();
    render(<AlbumSearchBox source={{ mapId: 'm1' }} onChoose={onChoose} />);
    fireEvent.change(box(), { target: { value: 'it' } });
    fireEvent.click(document.querySelector('[data-search-result="country:IT"]'));
    expect(onChoose).toHaveBeenLastCalledWith(results[1]);
    expect(box().value).toBe('');
    fireEvent.change(box(), { target: { value: 'su' } });
    fireEvent.submit(screen.getByRole('search'));
    expect(onChoose).toHaveBeenLastCalledWith(results[0]);
  });

  it('says when nothing is found, and Escape puts the results away without closing the panel', () => {
    usePhotoSearchResults.mockReturnValue({ text: 'zz', results: [], loading: false, error: null });
    render(<AlbumSearchBox source={{ shareCode: 'ABC' }} onChoose={vi.fn()} placeholder='Search…' />);
    expect(box().getAttribute('placeholder')).toBe('Search…');
    fireEvent.change(box(), { target: { value: 'zz' } });
    expect(document.querySelector('[data-search-empty]').textContent).toBe('Nothing found for “zz”.');
    const escape = new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true });
    act(() => box().dispatchEvent(escape));
    expect(escape.defaultPrevented).toBe(true);
    expect(document.querySelector('[data-search-results]')).toBeNull();
  });
});

describe('AlbumMenu', () => {
  const items = [
    { key: 'a', label: 'First', onSelect: vi.fn() },
    { key: 'b', label: 'Second', onSelect: vi.fn(), current: true },
  ];

  it('opens its list, a choice running and closing it, focus back on its button', () => {
    render(<AlbumMenu name='test' label='Things' button='Things' items={items} />);
    const button = screen.getByRole('button', { name: 'Things' });
    expect(button.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(button);
    expect(button.getAttribute('aria-expanded')).toBe('true');
    expect(screen.getByRole('button', { name: 'Second' }).getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(screen.getByRole('button', { name: 'First' }));
    expect(items[0].onSelect).toHaveBeenCalled();
    expect(button.getAttribute('aria-expanded')).toBe('false');
    expect(document.activeElement).toBe(button);
  });

  it('closes on Escape, the key handled so the panel stays, and on a press elsewhere', () => {
    render(<AlbumMenu name='test' label='Things' button='Things' items={items} />);
    const button = screen.getByRole('button', { name: 'Things' });
    fireEvent.click(button);
    const escape = new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true });
    act(() => screen.getByRole('button', { name: 'First' }).dispatchEvent(escape));
    expect(escape.defaultPrevented).toBe(true);
    expect(button.getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(button);
    fireEvent.pointerDown(document.body);
    expect(button.getAttribute('aria-expanded')).toBe('false');
  });
});

describe('AlbumActions', () => {
  it('has its words with room: Play my world, Add photos and the Slideshows menu', async () => {
    const onPlay = vi.fn();
    const onAddPhotos = vi.fn();
    render(<AlbumActions labelled canPlay onPlay={onPlay} onAddPhotos={onAddPhotos} showMapId='m1' source={{ mapId: 'm1', limit: 60 }} />);
    fireEvent.click(screen.getByRole('button', { name: 'Play my world' }));
    expect(onPlay).toHaveBeenCalledWith();
    fireEvent.click(screen.getByRole('button', { name: 'Add photos' }));
    expect(onAddPhotos).toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Slideshows' }));
    await act(async () => fireEvent.click(screen.getByRole('button', { name: 'Make a slideshow' })));
    await vi.waitFor(() => expect(document.querySelector('[data-show-maker="m1"]')).not.toBeNull());
    expect(JSON.parse(document.querySelector('[data-show-maker]').getAttribute('data-source'))).toEqual({ mapId: 'm1', limit: 60 });
  });

  it('is round icons with less room, small on a phone, the slideshows behind "…"', async () => {
    const { container, rerender } = render(<AlbumActions canPlay onPlay={vi.fn()} onAddPhotos={vi.fn()} showMapId='m1' source={{ mapId: 'm1' }} />);
    expect(screen.getByRole('button', { name: 'Play my world' }).textContent).toBe('');
    expect(container.querySelector('[data-album-actions]').className).toContain('gap-2');
    rerender(<AlbumActions small canPlay onPlay={vi.fn()} onAddPhotos={vi.fn()} showMapId='m1' source={{ mapId: 'm1' }} />);
    expect(screen.getByRole('button', { name: 'Play my world' }).className).toContain('size-8');
    expect(screen.getByRole('button', { name: 'Slideshows' }).className).toContain('size-8');
    fireEvent.click(screen.getByRole('button', { name: 'Slideshows' }));
    await act(async () => fireEvent.click(screen.getByRole('button', { name: 'Saved slideshows' })));
    await vi.waitFor(() => expect(document.querySelector('[data-saved-shows="m1"]')).not.toBeNull());
  });

  it('offers only what the viewer may do', () => {
    render(<AlbumActions labelled canPlay={false} onPlay={vi.fn()} source={{ mapId: 'm1' }} />);
    expect(screen.queryByRole('button', { name: 'Play my world' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Add photos' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Slideshows' })).toBeNull();
  });

  // 2 Jan 2027, the browser test run's finding 38: a visitor plays the owner's world
  it('plays the owner’s world for a visitor, its words cut short if long', () => {
    const { container, rerender } = render(<AlbumActions labelled canPlay onPlay={vi.fn()} whose='Riley' source={{ mapId: 'm1' }} />);
    expect(screen.getByText('Play Riley’s world').className).toContain('truncate');
    // The round button, with no room for words, is named so
    rerender(<AlbumActions canPlay onPlay={vi.fn()} whose='Riley' source={{ mapId: 'm1' }} />);
    expect(container.querySelector('[aria-label="Play Riley’s world"]')).not.toBeNull();
    rerender(<AlbumActions labelled canPlay onPlay={vi.fn()} whose='' source={{ mapId: 'm1' }} />);
    expect(screen.getByText('Play this map’s world')).toBeTruthy();
    expect(screen.queryByText('Play my world')).toBeNull();
  });
});

describe('AlbumSidebar', () => {
  it('lists its rows, each its picture or icon, its count, the one showing marked', () => {
    const onSelect = vi.fn();
    const { container } = render(
      <AlbumSidebar
        name='trip'
        label='Trips'
        rows={[
          { key: 't1', label: 'A very long trip name that wraps', sub: '2025', picture: '/t1.jpg', chevron: 'right', current: true, onSelect, data: { 'data-album-row': 't1' } },
          { key: 't2', label: 'Spring', sub: '2019', icon: <span data-icon />, chevron: 'right', onSelect, data: { 'data-album-row': 't2' } },
        ]}
      />,
    );
    expect(screen.getByRole('navigation', { name: 'Trips' })).toBeTruthy();
    const [first, second] = container.querySelectorAll('[data-album-row]');
    expect(first.getAttribute('aria-current')).toBe('true');
    expect(first.querySelector('img').getAttribute('src')).toBe('/t1.jpg');
    // A long name on two lines, never cut to one
    expect(first.querySelector('.line-clamp-2').textContent).toBe('A very long trip name that wraps');
    expect(second.hasAttribute('aria-current')).toBe(false);
    expect(second.querySelector('[data-icon]')).not.toBeNull();
    fireEvent.click(second);
    expect(onSelect).toHaveBeenCalled();
  });

  // 22 Dec 2026, the user's wish: Life's One Shots' tickets, with "more room for a photo"
  it('draws each row as a slim ticket, its photo filling the stub, its icon a gold stamp', () => {
    const { container } = render(
      <AlbumSidebar
        name='date'
        label='Years and months'
        rows={[
          { key: '2025', label: '2025', sub: '4 photos', picture: '/y.jpg', chevron: 'down', expanded: true, current: true, onSelect: vi.fn(), data: { 'data-album-date': '2025' } },
          { key: '2025-07', label: 'July', sub: '3 photos', picture: '/m.jpg', nested: true, chevron: 'right', onSelect: vi.fn(), data: { 'data-album-date': '2025-07' } },
          { key: 'all', label: 'Every photo', icon: <span data-icon />, onSelect: vi.fn(), data: { 'data-album-date': 'all' } },
        ]}
      />,
    );
    const [year, month, all] = container.querySelectorAll('li');
    for (const ticket of [year, month, all]) {
      expect(ticket.className.split(' ')).toEqual(expect.arrayContaining(['stub-ticket', 'stub-ticket-slim', 'relative', 'overflow-hidden']));
      // A notch at each end of the perforation, and the ticket's dashed line drawn over the photo
      expect(ticket.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
      expect(ticket.querySelector('[data-ticket-line]').className).toContain('stub-ticket-line');
    }
    // The one showing burgundy, the rest lighter when pointed at
    expect(year.className).toContain('stub-ticket-chosen');
    expect(year.className).not.toContain('stub-ticket-link');
    expect(month.className).toContain('stub-ticket-link');
    // The photo fills the stub to the ticket's edge, with no frame; the stub is a big one
    const stub = year.querySelector('[data-album-row-stub]');
    expect(stub.getAttribute('data-album-row-stub')).toBe('photo');
    expect(stub.className).toContain('border-dashed');
    expect(stub.className).toContain('min-h-20');
    expect(stub.querySelector('img').className.split(' ')).toEqual(expect.arrayContaining(['absolute', 'inset-0', 'object-cover']));
    expect(stub.querySelector('img').className).not.toContain('border');
    expect(year.querySelector('button').className).toContain('grid-cols-[7.5rem_minmax(0,1fr)_auto]');
    // A year's month is a smaller ticket, set in under it
    expect(month.className.split(' ')).toContain('ml-6');
    expect(month.querySelector('button').className).toContain('grid-cols-[5rem_minmax(0,1fr)_auto]');
    // No photo: its icon as a tilted gold rubber stamp
    expect(all.querySelector('[data-album-row-stub]').getAttribute('data-album-row-stub')).toBe('icon');
    expect(all.querySelector('[data-icon]').parentElement.className.split(' ')).toEqual(expect.arrayContaining(['border-double', 'border-atlas-gold', '-rotate-12']));
    // Its name is still just its words
    expect(year.querySelector('button').textContent).toBe('20254 photos');
    expect(year.querySelector('button').getAttribute('aria-expanded')).toBe('true');
  });
});

// 22 Dec 2026, the user's pick from the design lab, "option 8": the table's columns, the ticket's look
describe('AlbumPhotoRow', () => {
  const photo = {
    id: 'p1',
    kind: 'PHOTO',
    caption: 'Inside the Colosseum',
    thumbUrl: '/p1.jpg',
    takenAt: '2025-07-03T08:15:00.000Z',
    tripId: 't1',
    tags: ['ancient Rome', 'ruins', 'summer', 'stone', 'arches'],
  };
  const tripName = (id) => (id === 't1' ? 'Italian summer' : null);

  it('is a slim ticket, its photo filling the stub behind a punched perforation', () => {
    const { container } = render(<AlbumPhotoRow photo={photo} place='Colosseum, Italy' onPress={vi.fn()} />);
    const ticket = container.querySelector('[data-album-photo-row]');
    expect(ticket.className.split(' ')).toEqual(expect.arrayContaining(['stub-ticket', 'stub-ticket-slim', 'stub-ticket-link', 'overflow-hidden']));
    expect(ticket.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    expect(ticket.querySelector('[data-ticket-line]')).not.toBeNull();
    expect(ticket.querySelector('[data-album-row-stub]').className).toContain('border-dashed');
    expect(ticket.querySelector('[data-album-row-photo] img').getAttribute('src')).toBe('/p1.jpg');
    expect(screen.getByRole('button', { name: /^Open / })).toBeTruthy();
  });

  it('where it has room, its words each in its column under the headings', () => {
    const { container } = render(
      <>
        <AlbumRowHeadings />
        <AlbumPhotoRow photo={photo} place='Colosseum, Italy' onPress={vi.fn()} wide tripName={tripName} />
      </>,
    );
    const headings = container.querySelector('[data-album-row-headings]');
    expect(headings.getAttribute('aria-hidden')).toBe('true');
    expect([...headings.children].map((cell) => cell.textContent)).toEqual(['Photo', 'Name', 'Where', 'Taken', 'Trip', 'Tags']);
    const button = container.querySelector('[data-album-photo]');
    // The headings and the row share their columns
    const columns = (el) => el.className.split(' ').find((name) => name.startsWith('grid-cols-'));
    expect(columns(button)).toBe(columns(headings));
    expect(container.querySelector('[data-album-photo-row]').getAttribute('data-album-photo-row')).toBe('wide');
    const cells = [...button.children].slice(1).map((cell) => cell.textContent);
    expect(cells.slice(0, 4)).toEqual(['Inside the Colosseum', 'Colosseum, Italy', '3 Jul 2025', 'Italian summer']);
    // Three tags, then how many more
    expect(cells[4]).toBe('ancient Romeruinssummer+2');
  });

  it('narrower, its words stacked; a photo with no day taken says when it was added, and a dash for what it lacks', () => {
    const { container, rerender } = render(<AlbumPhotoRow photo={photo} place='Colosseum, Italy' onPress={vi.fn()} tripName={tripName} />);
    const button = container.querySelector('[data-album-photo]');
    expect(container.querySelector('[data-album-photo-row]').getAttribute('data-album-photo-row')).toBe('stacked');
    expect(button.textContent).toContain('Taken 3 Jul 2025');
    expect(button.textContent).toContain('Italian summer');
    const added = { id: 'p2', kind: 'PHOTO', thumbUrl: '/p2.jpg', countryCode: 'FR', takenAt: null, addedAt: '2026-12-21T10:00:00Z' };
    rerender(<AlbumPhotoRow photo={added} place='France' onPress={vi.fn()} wide tripName={tripName} />);
    const cells = [...container.querySelector('[data-album-photo]').children].slice(1).map((cell) => cell.textContent);
    // Its name is its place, so the place isn't said twice
    expect(cells).toEqual(['France', '–', 'Added 21 Dec 2026', '–', '–']);
  });

  it('while photos are chosen, a tick on its photo and the brighter gold edge', () => {
    const onPress = vi.fn();
    const { container, rerender } = render(<AlbumPhotoRow photo={photo} selecting onPress={onPress} />);
    const button = container.querySelector('[data-album-photo]');
    expect(button.getAttribute('aria-pressed')).toBe('false');
    expect(container.querySelector('[data-album-row-check]').getAttribute('data-album-row-check')).toBe('');
    fireEvent.click(button);
    expect(onPress).toHaveBeenCalledWith(photo);
    rerender(<AlbumPhotoRow photo={photo} selecting chosen onPress={onPress} />);
    expect(container.querySelector('[data-album-row-check]').getAttribute('data-album-row-check')).toBe('chosen');
    expect(container.querySelector('[data-album-photo-row]').className).toContain('stub-ticket-you');
  });
});

describe('AlbumFolderCards', () => {
  it('shows each album as a card, its name and line over its photo, a trip’s year in place of its days', () => {
    const onOpen = vi.fn();
    const folders = [
      { key: 'FR', title: 'France', line: '3 photos · 2019', cover: { thumbUrl: '/fr.jpg' } },
      { key: 't1', title: 'Italian summer', line: '3 photos · 2 Jul 2025 – 16 Jul 2025', cardLine: '3 photos · 2025', cover: null },
    ];
    const { container } = render(<AlbumFolderCards label='Albums' folders={folders} onOpen={onOpen} />);
    const [france, trip] = container.querySelectorAll('[data-photo-folder]');
    expect(france.textContent).toBe('France3 photos · 2019');
    expect(france.querySelector('img').getAttribute('src')).toBe('/fr.jpg');
    expect(trip.textContent).toBe('Italian summer3 photos · 2025');
    fireEvent.click(trip);
    expect(onOpen).toHaveBeenCalledWith(folders[1]);
  });

  // 19 Dec 2026, the user's wish: the landmark cards' white frame, but never at an angle
  it('is a print in the landmark cards’ white frame, straight and square', () => {
    const folders = [{ key: 'FR', title: 'France', line: '3 photos · 2019', cover: { thumbUrl: '/fr.jpg' } }];
    const { container } = render(<AlbumFolderCards label='Albums' folders={folders} onOpen={vi.fn()} />);
    const classes = container.querySelector('[data-photo-folder]').className.split(' ');
    expect(classes).toEqual(expect.arrayContaining(['border-4', 'border-photo-white', 'shadow-paper']));
    expect(classes.filter((name) => /rotate|rounded/.test(name))).toEqual([]);
  });
});

describe('AlbumPhotoTile', () => {
  const photo = { id: 'p1', kind: 'PHOTO', thumbUrl: '/p1.jpg', countryCode: 'FR', caption: 'The tower' };

  it('opens its photo, with where it was taken along its foot', () => {
    const onPress = vi.fn();
    const { container } = render(<AlbumPhotoTile photo={photo} caption='Eiffel Tower, France' onPress={onPress} />);
    const tile = container.querySelector('[data-album-photo="p1"]');
    expect(tile.getAttribute('aria-label')).toMatch(/^Open /);
    expect(tile.hasAttribute('aria-pressed')).toBe(false);
    expect(tile.querySelector('[data-album-caption]').textContent).toBe('Eiffel Tower, France');
    fireEvent.click(tile);
    expect(onPress).toHaveBeenCalledWith(photo);
  });

  it('is chosen or not while photos are being chosen', () => {
    const { container } = render(<AlbumPhotoTile photo={photo} selecting chosen onPress={vi.fn()} />);
    const tile = container.querySelector('[data-album-photo="p1"]');
    expect(tile.getAttribute('aria-label')).toMatch(/^Choose /);
    expect(tile.getAttribute('aria-pressed')).toBe('true');
    // A white ring just inside its edge (never gold: 22 Dec 2026, the user's wish), drawn over the photo (no frame, so none outside it)
    const ring = tile.querySelector('[data-album-chosen-ring]');
    expect(ring.className.split(' ')).toEqual(expect.arrayContaining(['ring-inset', 'ring-photo-white']));
    expect(tile.lastElementChild).toBe(ring);
  });

  it('has no ring when not chosen', () => {
    const { container } = render(<AlbumPhotoTile photo={photo} selecting onPress={vi.fn()} />);
    expect(container.querySelector('[data-album-chosen-ring]')).toBeNull();
  });

  // 21 Dec 2026, the user's wish: no white frame, the photo edge to edge, square and straight
  it('is the photo alone, edge to edge, straight and square, raised when focused', () => {
    const { container } = render(<AlbumPhotoTile photo={photo} onPress={vi.fn()} />);
    const classes = container.querySelector('[data-album-photo="p1"]').className.split(' ');
    expect(classes.filter((name) => /border|shadow|rotate|rounded|ring/.test(name))).toEqual([]);
    expect(classes).toContain('focus-visible:z-10');
  });
});
