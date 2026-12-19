// The photo album's views with a list down the side (17 Dec 2026, the user's redesign): By date
// taken (AlbumDateView), By country and By trip (AlbumFolderView), Search by tag (AlbumTagView).
// The gallery has its own tests (AlbumGallery.test.jsx): a stand-in here shows what it got.
import React, { useState } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import AlbumDateView from '@/components/photos/album/AlbumDateView';
import AlbumFolderView from '@/components/photos/album/AlbumFolderView';
import AlbumTagView from '@/components/photos/album/AlbumTagView';

vi.mock('@/components/photos/album/AlbumGallery', () => ({
  default: (props) => (
    <div data-gallery data-filters={JSON.stringify(props.filters)} data-sort-kind={props.sortKind} data-title={props.title ?? ''} data-sub={props.sub ?? ''} data-play-title={props.playTitle ?? ''} data-headed={String(Boolean(props.headingFor))}>
      {props.back ? (
        <button type='button' onClick={props.back.onBack}>
          {props.back.label}
        </button>
      ) : null}
      {props.children}
      {props.beforeGrid}
    </div>
  ),
}));
vi.mock('@/components/photos/AlbumTagActions', () => ({ default: (props) => <div data-tag-actions={props.tag} data-count={props.count} /> }));
vi.mock('@/components/photos/TagPhotosDialog', () => ({ default: (props) => <div data-tag-dialog={props.mapId} /> }));

const source = { mapId: 'm1' };
const base = { mapId: 'm1', limit: 60, display: true };
const gallery = () => document.querySelector('[data-gallery]');
const galleryFilters = () => JSON.parse(gallery().getAttribute('data-filters'));
const row = (key, attr) => document.querySelector(`[${attr}="${key}"]`);

beforeEach(() => sessionStorage.clear());

describe('AlbumDateView', () => {
  const groups = {
    months: [
      { month: '2024-02', count: 3, cover: { thumbUrl: '/feb.jpg' } },
      { month: '2024-01', count: 2, cover: null },
      { month: '2019-06', count: 4, cover: { thumbUrl: '/jun.jpg' } },
    ],
  };
  const dateRow = (key) => row(key, 'data-album-date');

  it('lists the years down the side, newest first, with every photo under its month beside them', () => {
    const { container } = render(<AlbumDateView groups={groups} source={source} total={9} gallery={{}} />);
    const nav = container.querySelector('[data-album-sidebar="date"]');
    expect([...nav.querySelectorAll('button')].map((b) => b.getAttribute('data-album-date'))).toEqual(['all', '2024', '2019']);
    expect(dateRow('all').getAttribute('aria-current')).toBe('true');
    expect(dateRow('2024').textContent).toContain('5 photos');
    expect(dateRow('2024').querySelector('img').getAttribute('src')).toBe('/feb.jpg');
    expect(galleryFilters()).toEqual(base);
    expect(gallery().getAttribute('data-sort-kind')).toBe('taken');
    expect(gallery().getAttribute('data-headed')).toBe('true');
  });

  it('opens a year to its months, showing the year, then a month, and back to every photo', () => {
    render(<AlbumDateView groups={groups} source={source} total={9} gallery={{}} />);
    fireEvent.click(dateRow('2024'));
    expect(dateRow('2024').getAttribute('aria-expanded')).toBe('true');
    expect(dateRow('2024').getAttribute('aria-current')).toBe('true');
    expect(gallery().getAttribute('data-title')).toBe('2024');
    expect(galleryFilters()).toEqual({ ...base, search: { shotFrom: '2024-01-01', shotTo: '2025-01-01' } });
    fireEvent.click(dateRow('2024-02'));
    expect(dateRow('2024-02').getAttribute('aria-current')).toBe('true');
    expect(gallery().getAttribute('data-title')).toBe('February 2024');
    expect(gallery().getAttribute('data-sub')).toBe('3 photos');
    expect(galleryFilters().search).toEqual({ shotFrom: '2024-02-01', shotTo: '2024-03-01' });
    fireEvent.click(screen.getByRole('button', { name: 'Every photo' }));
    expect(galleryFilters()).toEqual(base);
  });

  it('on a phone, shows the years alone until one is pressed, with a way back to them', () => {
    render(<AlbumDateView groups={groups} source={source} total={9} onPhone gallery={{}} />);
    expect(gallery()).toBeNull();
    fireEvent.click(dateRow('2019'));
    expect(gallery()).toBeNull();
    expect(dateRow('2019-all').textContent).toContain('All of 2019');
    fireEvent.click(dateRow('2019-06'));
    expect(gallery().getAttribute('data-title')).toBe('June 2019');
    expect(document.querySelector('[data-album-sidebar]')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Back to the years' }));
    expect(gallery()).toBeNull();
    expect(dateRow('2019')).not.toBeNull();
  });
});

describe('AlbumFolderView', () => {
  const groups = {
    total: 9,
    countries: [
      { countryCode: 'VN', count: 5, firstShotAt: '2012-03-02', lastShotAt: '2020-01-05', cover: { thumbUrl: '/vn.jpg' } },
      { countryCode: 'FR', count: 1, firstShotAt: '2019-06-01', lastShotAt: '2019-06-01', cover: null },
    ],
    unplaced: null,
    trips: [
      { tripId: 't1', count: 3, cover: null },
      { tripId: 't2', count: 2, cover: null },
    ],
    noTrip: { count: 4, cover: null },
    groups: [
      { countryCode: 'VN', tripId: 't1', count: 3 },
      { countryCode: 'VN', tripId: 't2', count: 2 },
      { countryCode: 'FR', tripId: null, count: 1 },
    ],
  };
  const trips = [
    { id: 't1', title: 'Vietnam 2012', startDate: '2012-03-01', endDate: '2012-03-10' },
    { id: 't2', title: 'Vietnam 2020', startDate: '2020-01-02', endDate: '2020-01-12' },
  ];
  const folderRow = (key) => row(key, 'data-album-row');

  it('by country, lists the countries down the side and their albums as cards, sorted as chosen', () => {
    const { container } = render(<AlbumFolderView kind='country' groups={groups} trips={trips} source={source} gallery={{}} />);
    expect(folderRow('FR').textContent).toContain('France (1)');
    expect(folderRow('VN').textContent).toContain('Vietnam (5)');
    const cards = () => [...container.querySelectorAll('[data-album-cards] [data-photo-folder]')].map((c) => c.getAttribute('data-photo-folder'));
    expect(cards()).toEqual(['FR', 'VN']);
    expect(container.querySelector('[data-photo-folder="VN"]').textContent).toContain('5 photos · 2012 to 2020');
    fireEvent.click(screen.getByRole('button', { name: /^Sort: / }));
    fireEvent.click(screen.getByRole('button', { name: 'Most photos first' }));
    expect(cards()).toEqual(['VN', 'FR']);
  });

  // 19 Dec 2026, the user's report: on a phone the cards sat a little inside the controls above
  // them. The room round them (for the focus ring and shadow) reaches out past the bar's edges
  it('lets the room round its cards reach out past the bar’s edges, so they line up with it', () => {
    const { container } = render(<AlbumFolderView kind='country' groups={groups} trips={trips} source={source} gallery={{}} onPhone />);
    const scroll = container.querySelector('[data-album-cards-scroll]');
    expect(scroll.contains(container.querySelector('[data-album-cards]'))).toBe(true);
    expect(scroll.className.split(' ')).toEqual(expect.arrayContaining(['-mx-1', 'p-1']));
  });

  it('opens a country’s album, its trips’ smaller albums to choose from, and back to the cards', () => {
    const { container } = render(<AlbumFolderView kind='country' groups={groups} trips={trips} source={source} gallery={{}} />);
    fireEvent.click(container.querySelector('[data-photo-folder="VN"]'));
    expect(folderRow('VN').getAttribute('aria-current')).toBe('true');
    expect(gallery().getAttribute('data-title')).toBe('Vietnam');
    expect(galleryFilters()).toEqual({ ...base, country: 'VN' });
    expect(gallery().getAttribute('data-sort-kind')).toBe('gallery');
    const choices = [...container.querySelectorAll('[data-album-folder="VN"] [aria-pressed]')].map((b) => b.textContent);
    expect(choices).toEqual(['Every photo (5)', 'Vietnam 2012 (3)', 'Vietnam 2020 (2)']);
    fireEvent.click(screen.getByRole('button', { name: 'Vietnam 2020 (2)' }));
    expect(galleryFilters()).toEqual({ ...base, tripId: 't2', country: 'VN' });
    fireEvent.click(screen.getByRole('button', { name: 'All countries' }));
    expect(gallery()).toBeNull();
    expect(container.querySelector('[data-album-cards]')).not.toBeNull();
  });

  it('by trip, opens on the newest trip on a wide screen, with the countries it went to', () => {
    const { container } = render(<AlbumFolderView kind='trip' groups={groups} trips={trips} source={source} gallery={{}} />);
    expect(folderRow('t2').getAttribute('aria-current')).toBe('true');
    expect(gallery().getAttribute('data-title')).toBe('Vietnam 2020');
    expect(gallery().getAttribute('data-sub')).toMatch(/^Vietnam · 2 photos · /);
    expect(galleryFilters()).toEqual({ ...base, tripId: 't2' });
    // The year beside each trip down the side
    expect(folderRow('t1').textContent).toContain('2012');
    // "All trips": the cards, each its year
    fireEvent.click(screen.getByRole('button', { name: 'All trips' }));
    expect(gallery()).toBeNull();
    expect(container.querySelector('[data-photo-folder="t2"]').textContent).toContain('2 photos · 2020');
    // The photos on no trip by the day taken
    fireEvent.click(folderRow('none'));
    expect(gallery().getAttribute('data-sort-kind')).toBe('taken');
    expect(galleryFilters()).toEqual({ ...base, tripId: 'none' });
  });

  it('on a phone, shows the cards alone, an album taking their place under a way back', () => {
    const { container } = render(<AlbumFolderView kind='trip' groups={groups} trips={trips} source={source} onPhone gallery={{}} />);
    expect(container.querySelector('[data-album-sidebar]')).toBeNull();
    expect(gallery()).toBeNull();
    fireEvent.click(container.querySelector('[data-photo-folder="t1"]'));
    expect(gallery().getAttribute('data-title')).toBe('Vietnam 2012');
    expect(container.querySelector('[data-album-cards]')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'All trips' }));
    expect(container.querySelector('[data-album-cards]')).not.toBeNull();
  });

  it('with no trip albums, says how photos go on a trip and opens those on none', () => {
    const loose = { ...groups, trips: [], groups: [] };
    render(<AlbumFolderView kind='trip' groups={loose} trips={[]} source={source} editor gallery={{}} />);
    expect(screen.getByText('No trip albums yet')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'See the photos on no trip (4)' }));
    expect(galleryFilters()).toEqual({ ...base, tripId: 'none' });
  });

  it('shows the loading page, the error, or its empty page with no folders', () => {
    const { rerender, container } = render(<AlbumFolderView kind='country' groups={null} loading source={source} gallery={{}} />);
    expect(container.querySelector('[data-panel-busy]')).not.toBeNull();
    rerender(<AlbumFolderView kind='country' groups={null} error='The folders could not be loaded.' source={source} gallery={{}} />);
    expect(screen.getByRole('alert').textContent).toBe('The folders could not be loaded.');
    rerender(<AlbumFolderView kind='country' groups={{ countries: [], trips: [], groups: [] }} source={source} gallery={{}} />);
    expect(screen.getByText('No countries yet')).toBeTruthy();
  });
});

describe('AlbumTagView', () => {
  const tags = [
    { tag: 'Mountains', count: 4 },
    { tag: 'sunset', count: 2 },
  ];
  // The panel keeps the filters; here a small holder does
  function Holder({ start = [], onPlay = null, ...props }) {
    const [filters, setFilters] = useState(start);
    return <AlbumTagView source={source} tags={tags} filters={filters} onFilters={setFilters} onPlay={onPlay} onTagsChanged={vi.fn()} gallery={{}} {...props} />;
  }
  const tagRow = (tag) => row(tag, 'data-photo-tag');

  it('lists the tags down the side, each its icon and count, and says what to do with none chosen', () => {
    const { container } = render(<Holder canTag />);
    expect(row('', 'data-all-tags').getAttribute('aria-current')).toBe('true');
    expect(tagRow('Mountains').textContent).toContain('4 photos');
    expect(tagRow('Mountains').querySelector('[data-tag-icon]').getAttribute('data-tag-icon')).toBe('mountain');
    expect(container.querySelector('[data-tag-help]').textContent).toContain('Your tags');
    expect(gallery()).toBeNull();
  });

  it('shows a tag’s photos, its name a filter to take off, playing them and its editors’ rename and delete', () => {
    const onPlay = vi.fn();
    render(<Holder canTag onPlay={onPlay} />);
    fireEvent.click(tagRow('Mountains'));
    expect(tagRow('Mountains').getAttribute('aria-current')).toBe('true');
    expect(galleryFilters()).toEqual({ ...base, search: { tag: 'Mountains' } });
    expect(document.querySelector('[data-tag-actions]').getAttribute('data-tag-actions')).toBe('Mountains');
    expect(document.querySelector('[data-tag-actions]').getAttribute('data-count')).toBe('4');
    fireEvent.click(screen.getByRole('button', { name: 'Play these' }));
    expect(onPlay).toHaveBeenCalledWith(expect.objectContaining({ title: expect.stringContaining('Mountains') }));
    fireEvent.click(screen.getByRole('button', { name: 'Take off Mountains' }));
    expect(gallery()).toBeNull();
    expect(row('', 'data-all-tags').getAttribute('aria-current')).toBe('true');
  });

  it('keeps the search’s other finds when a tag is chosen, and clears them all', () => {
    render(<Holder start={[{ kind: 'country', value: 'IT', label: 'Italy' }]} />);
    expect(galleryFilters()).toMatchObject({ country: 'IT' });
    fireEvent.click(tagRow('sunset'));
    expect(galleryFilters()).toMatchObject({ country: 'IT', search: { tag: 'sunset' } });
    // A viewer: no rename or delete
    expect(document.querySelector('[data-tag-actions]')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'Clear the search' }));
    expect(gallery()).toBeNull();
  });

  it('on a phone, the tags are chips over the photos', () => {
    const { container } = render(<Holder onPhone canTag />);
    expect(container.querySelector('[data-album-sidebar]')).toBeNull();
    fireEvent.click(tagRow('sunset'));
    expect(tagRow('sunset').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(tagRow('sunset'));
    expect(tagRow('sunset').getAttribute('aria-pressed')).toBe('false');
    expect(container.querySelector('[data-photo-tags] [data-tag-photos]')).not.toBeNull();
  });

  it('with no tags, says how to tag them, and opens "Tag photos" for an editor', async () => {
    const { container } = render(<AlbumTagView source={source} tags={[]} filters={[]} onFilters={vi.fn()} canTag onTagsChanged={vi.fn()} gallery={{}} />);
    expect(container.querySelector('[data-no-tags]').textContent).toContain('Tag your photos');
    await act(async () => fireEvent.click(container.querySelector('[data-tag-photos]')));
    await vi.waitFor(() => expect(document.querySelector('[data-tag-dialog="m1"]')).not.toBeNull());
  });

  it('tells a viewer there are no tags yet, with nothing to press', () => {
    const { container } = render(<AlbumTagView source={source} tags={[]} filters={[]} onFilters={vi.fn()} onTagsChanged={vi.fn()} gallery={{}} />);
    expect(container.querySelector('[data-no-tags]').textContent).toContain('No tags yet');
    expect(container.querySelector('[data-tag-photos]')).toBeNull();
  });
});
