// "Tag photos" (components/photos/TagPhotosDialog.jsx; docs/API.md "Photo tags and search",
// docs/history/HISTORY.md job 11): a tag, new or the map's, given to the photos chosen at once
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import TagPhotosDialog from '@/components/photos/TagPhotosDialog';
import { tagPhotos } from '@/api/travelApi';
import usePhotoPage from '@/hooks/usePhotoPage';

vi.mock('@/api/travelApi', () => ({ tagPhotos: vi.fn() }));
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoTags', () => ({ default: () => ({ tags: null, loading: false, error: null, setTags: () => {} }) }));

const PHOTOS = [
  { id: 'p1', thumbUrl: '/1.jpg', caption: 'Beach' },
  { id: 'p2', thumbUrl: '/2.jpg', caption: 'Secret', hidden: true },
];
const TAGS = [
  { tag: 'sunset', count: 3 },
  { tag: 'Food', count: 1 },
];
let onDone;
let onClose;
beforeEach(() => {
  vi.clearAllMocks();
  onDone = vi.fn();
  onClose = vi.fn();
  usePhotoPage.mockReturnValue({ photos: PHOTOS, loading: false, error: null, nextCursor: null, loadMore: vi.fn() });
  tagPhotos.mockResolvedValue({ tag: 'sunset', tagged: 1, already: 1, full: 0, missing: 0, tags: TAGS });
});

const open = () => render(<TagPhotosDialog mapId='m1' source={{ mapId: 'm1', display: true }} tags={TAGS} onDone={onDone} onClose={onClose} />);
const tile = (id) => document.querySelector(`[data-show-photo="${id}"]`);
const submit = () => [...document.querySelectorAll('button[type="submit"]')].at(-1);

describe('TagPhotosDialog', () => {
  it('offers the map’s tags and every photo, hidden ones too', () => {
    open();
    expect(document.querySelector('[role="dialog"]').textContent).toContain('Tag photos');
    expect(usePhotoPage).toHaveBeenCalledWith({ mapId: 'm1', display: true });
    expect([...document.querySelectorAll('[data-tag-choices] button')].map((b) => b.textContent)).toEqual(['sunset', 'Food']);
    expect(tile('p2').disabled).toBe(false);
    expect(submit().textContent).toBe('Tag the photos');
  });

  it('asks for a tag and photos before sending', async () => {
    open();
    await act(async () => fireEvent.click(submit()));
    expect(screen.getByRole('alert').textContent).toBe('Write the tag to give them.');
    fireEvent.click(document.querySelector('[data-tag-choices] button'));
    await act(async () => fireEvent.click(submit()));
    expect(screen.getByRole('alert').textContent).toBe('Choose the photos to tag.');
    expect(tagPhotos).not.toHaveBeenCalled();
  });

  it('tags the photos chosen and says what it did', async () => {
    open();
    fireEvent.click(document.querySelector('[data-tag-choices] button'));
    expect(document.querySelector('[data-tag-choices] button').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(tile('p1'));
    fireEvent.click(tile('p2'));
    expect(submit().textContent).toBe('Tag 2 photos');
    await act(async () => fireEvent.click(submit()));
    expect(tagPhotos).toHaveBeenCalledWith('m1', 'sunset', ['p1', 'p2']);
    expect(onDone).toHaveBeenCalledWith(expect.objectContaining({ tags: TAGS }));
    expect(document.querySelector('[data-tagged]').textContent).toContain('1 photo tagged “sunset”. 1 photo had it already.');
    fireEvent.click(screen.getByText('Tag some more'));
    expect(screen.getByLabelText('Tag').value).toBe('');
    fireEvent.click(screen.getAllByText('Cancel').at(-1));
    expect(onClose).toHaveBeenCalled();
  });

  // Photos chosen in the photo album first (17 Dec 2026, the user's redesign), hidden ones too
  it('starts with the photos chosen in the album ticked', async () => {
    render(<TagPhotosDialog mapId='m1' source={{ mapId: 'm1' }} tags={TAGS} startWith={PHOTOS} onDone={onDone} onClose={onClose} />);
    expect(tile('p1').getAttribute('aria-pressed')).toBe('true');
    expect(tile('p2').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(document.querySelector('[data-tag-choices] button'));
    expect(submit().textContent).toBe('Tag 2 photos');
    await act(async () => fireEvent.click(submit()));
    expect(tagPhotos).toHaveBeenCalledWith('m1', 'sunset', ['p1', 'p2']);
  });

  it('says when tagging fails', async () => {
    tagPhotos.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Choose 1 to 500 photos and a tag of up to 30 characters.' }));
    open();
    fireEvent.change(screen.getByLabelText('Tag'), { target: { value: 'beach' } });
    fireEvent.click(tile('p1'));
    await act(async () => fireEvent.click(submit()));
    expect(screen.getByRole('alert').textContent).toBe('Choose 1 to 500 photos and a tag of up to 30 characters.');
    expect(onDone).not.toHaveBeenCalled();
  });
});
