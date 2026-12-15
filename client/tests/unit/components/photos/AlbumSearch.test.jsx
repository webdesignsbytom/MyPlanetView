// The photo album's "Search by tag" (components/photos/AlbumSearch.jsx; docs/API.md "Photo tags
// and search"; 15 Dec 2026, the user's wish): the map's tags, a search over what the map knows,
// the filters chosen, "Play these", and its editors' "Tag photos", rename and delete
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import AlbumSearch from '@/components/photos/AlbumSearch';
import { searchPhotos } from '@/api/travelApi';
import usePhotoTags from '@/hooks/usePhotoTags';
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';

vi.mock('@/api/travelApi', () => ({ searchPhotos: vi.fn(), renamePhotoTag: vi.fn(), deletePhotoTag: vi.fn() }));
vi.mock('@/hooks/usePhotoTags', () => ({ default: vi.fn() }));
// The list itself: what it was asked for
vi.mock('@/components/photos/AlbumList', () => ({
  default: (props) => <div data-album-list={JSON.stringify(props.filters)} data-empty={props.emptyText} />,
}));
vi.mock('@/components/photos/TagPhotosDialog', () => ({
  default: (props) => (
    <div data-tag-dialog={JSON.stringify(props.source)} data-tags={props.tags.length}>
      <button type='button' onClick={() => props.onDone({ tag: 'Dusk', tagged: 2, tags: [{ tag: 'Dusk', count: 2 }] })}>
        Tag them
      </button>
      <button type='button' onClick={props.onClose}>
        Close the dialog
      </button>
    </div>
  ),
}));

const TAGS = [
  { tag: 'sunset', count: 3 },
  { tag: 'Food', count: 1 },
];
const RESULTS = [
  { kind: 'tag', value: 'sunset', label: 'sunset', count: 3 },
  { kind: 'country', value: 'FR', label: 'France', count: 9 },
  { kind: 'caption', value: 'fr', label: 'fr', count: 2 },
];
let setTags;
beforeEach(() => {
  vi.clearAllMocks();
  setTags = vi.fn();
  usePhotoTags.mockReturnValue({ tags: TAGS, loading: false, error: null, setTags });
  searchPhotos.mockResolvedValue({ results: RESULTS });
});

const list = () => JSON.parse(document.querySelector('[data-album-list]').getAttribute('data-album-list'));
const searchBox = () => screen.getByLabelText('Search the photos');

describe('AlbumSearch', () => {
  it('lists the map’s tags, and one pressed shows its photos', () => {
    render(<AlbumSearch source={{ mapId: 'm1' }} />);
    expect(usePhotoTags).toHaveBeenCalledWith({ mapId: 'm1', version: 0 });
    expect([...document.querySelectorAll('[data-photo-tag]')].map((b) => b.textContent)).toEqual(['sunset3', 'Food1']);
    expect(document.querySelector('[data-album-list]')).toBeNull();
    fireEvent.click(document.querySelector('[data-photo-tag="sunset"]'));
    expect(list()).toEqual({ mapId: 'm1', ...MAP_PHOTOS, search: { tag: 'sunset' } });
    expect(document.querySelector('[data-search-filter="tag"]').textContent).toBe('Tag: sunset');
    // Taken off again: the tags once more
    fireEvent.click(screen.getByLabelText('Take off Tag: sunset'));
    expect(document.querySelector('[data-photo-tags]')).toBeTruthy();
  });

  it('says when there are no tags yet, an editor how to add them', () => {
    usePhotoTags.mockReturnValue({ tags: [], loading: false, error: null, setTags });
    const { unmount } = render(<AlbumSearch source={{ mapId: 'm1' }} canTag />);
    expect(document.querySelector('[data-no-tags]').textContent).toContain('press “Tag photos”');
    unmount();
    render(<AlbumSearch source={{ shareCode: 'ABC' }} />);
    expect(document.querySelector('[data-no-tags]').textContent).toBe('No tags yet. You can still search for places, trips, years and captions.');
  });

  it('searches a moment after typing, and narrows the photos by each thing chosen', async () => {
    render(<AlbumSearch source={{ mapId: 'm1' }} />);
    fireEvent.change(searchBox(), { target: { value: ' fr ' } });
    await waitFor(() => expect(document.querySelector('[data-search-result="country:FR"]')).toBeTruthy());
    expect(searchPhotos).toHaveBeenCalledWith({ mapId: 'm1', shareCode: null }, 'fr');
    expect([...document.querySelectorAll('[data-search-results] h3')].map((h) => h.textContent)).toEqual(['Tags', 'Places', 'Captions']);
    expect(document.querySelector('[data-search-result="caption:fr"]').textContent).toBe('“fr” in a caption2 photos');
    fireEvent.click(document.querySelector('[data-search-result="country:FR"]'));
    // The box empties, the filter shows, the list narrows
    expect(searchBox().value).toBe('');
    expect(list()).toEqual({ mapId: 'm1', ...MAP_PHOTOS, country: 'FR' });
    fireEvent.change(searchBox(), { target: { value: 'sun' } });
    await waitFor(() => expect(document.querySelector('[data-search-result="tag:sunset"]')).toBeTruthy());
    fireEvent.click(document.querySelector('[data-search-result="tag:sunset"]'));
    expect(list()).toEqual({ mapId: 'm1', ...MAP_PHOTOS, country: 'FR', search: { tag: 'sunset' } });
    expect([...document.querySelectorAll('[data-search-filter]')].map((b) => b.textContent)).toEqual(['Place: France', 'Tag: sunset']);
    fireEvent.click(screen.getByText('Clear the search'));
    expect(document.querySelector('[data-search-filter]')).toBeNull();
  });

  it('chooses the first thing found when the search is sent, and says when nothing is', async () => {
    render(<AlbumSearch source={{ mapId: 'm1' }} />);
    fireEvent.change(searchBox(), { target: { value: 'sun' } });
    await waitFor(() => expect(document.querySelector('[data-search-result]')).toBeTruthy());
    fireEvent.submit(document.querySelector('form[role="search"]'));
    expect(list().search).toEqual({ tag: 'sunset' });
    searchPhotos.mockResolvedValue({ results: [] });
    fireEvent.change(searchBox(), { target: { value: 'zebra' } });
    await waitFor(() => expect(document.querySelector('[data-search-empty]')).toBeTruthy());
    expect(document.querySelector('[data-search-empty]').textContent).toBe('Nothing found for “zebra”.');
    searchPhotos.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Search for 1 to 60 characters.' }));
    fireEvent.change(searchBox(), { target: { value: 'zebras' } });
    await waitFor(() => expect(screen.getByRole('alert').textContent).toBe('Search for 1 to 60 characters.'));
  });

  it('plays what it shows', () => {
    const onPlay = vi.fn();
    render(<AlbumSearch source={{ shareCode: 'ABC' }} onPlay={onPlay} />);
    fireEvent.click(document.querySelector('[data-photo-tag="sunset"]'));
    fireEvent.click(screen.getByText('Play these'));
    expect(onPlay).toHaveBeenCalledWith({ source: { shareCode: 'ABC', search: { tag: 'sunset' } }, country: undefined, title: 'sunset' });
  });

  it('gives only its editors “Tag photos” and the chosen tag’s rename and delete', async () => {
    const { unmount } = render(<AlbumSearch source={{ mapId: 'm1' }} />);
    expect(screen.queryByText('Tag photos')).toBeNull();
    fireEvent.click(document.querySelector('[data-photo-tag="sunset"]'));
    expect(document.querySelector('[data-tag-actions]')).toBeNull();
    unmount();
    render(<AlbumSearch source={{ mapId: 'm1' }} canTag version={2} />);
    fireEvent.click(document.querySelector('[data-photo-tag="sunset"]'));
    expect(document.querySelector('[data-tag-actions]')).toBeTruthy();
    // "Tag photos" opens its dialog over the photos the search shows, with the map's tags
    await act(async () => fireEvent.click(screen.getByText('Tag photos')));
    const dialog = await waitFor(() => document.querySelector('[data-tag-dialog]'));
    expect(JSON.parse(dialog.getAttribute('data-tag-dialog'))).toEqual({ mapId: 'm1', ...MAP_PHOTOS, search: { tag: 'sunset' } });
    expect(dialog.getAttribute('data-tags')).toBe('2');
    fireEvent.click(screen.getByText('Tag them'));
    expect(setTags).toHaveBeenCalledWith([{ tag: 'Dusk', count: 2 }]);
    // The tags asked for again, the photos too
    expect(usePhotoTags).toHaveBeenLastCalledWith({ mapId: 'm1', version: 3 });
    fireEvent.click(screen.getByText('Close the dialog'));
    expect(document.querySelector('[data-tag-dialog]')).toBeNull();
  });
});
