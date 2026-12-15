import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import PhotoTagList from '@/components/photos/PhotoTagList';
import { updatePhoto } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ updatePhoto: vi.fn() }));

const photo = (tags = []) => ({ id: 'p1', tags });
const tagNames = () => [...document.querySelectorAll('[data-photo-tag]')].map((li) => li.getAttribute('data-photo-tag'));

// 15 Dec 2026, the user's wish: in the photo viewer, "display and image tags and allow people to add new tags"
describe('PhotoTagList', () => {
  beforeEach(() => vi.clearAllMocks());

  it('shows a viewer the tags, with nothing to change, and nothing at all when there are none', () => {
    const { container, rerender } = render(<PhotoTagList photo={photo(['sunset', 'boat trip'])} />);
    expect(screen.getByRole('heading', { name: 'Tags' })).toBeTruthy();
    expect(tagNames()).toEqual(['sunset', 'boat trip']);
    expect(container.querySelector('input')).toBeNull();
    expect(container.querySelector('button')).toBeNull();
    rerender(<PhotoTagList photo={photo([])} />);
    expect(container.querySelector('[data-photo-tags]')).toBeNull();
  });

  it('lets an editor add a tag with the plus, saved at once as the whole list, the box emptied', async () => {
    const onChanged = vi.fn();
    updatePhoto.mockResolvedValue({ photo: { id: 'p1', tags: ['sunset', 'harbour'] } });
    render(<PhotoTagList photo={photo(['sunset'])} canEdit onChanged={onChanged} />);
    const box = screen.getByLabelText('A new tag');
    expect(box.getAttribute('placeholder')).toBe('Add a tag');
    expect(screen.getByLabelText('Add this tag').disabled).toBe(true);
    fireEvent.change(box, { target: { value: '  #harbour ' } });
    fireEvent.click(screen.getByLabelText('Add this tag'));
    await waitFor(() => expect(onChanged).toHaveBeenCalledWith({ id: 'p1', tags: ['sunset', 'harbour'] }));
    expect(updatePhoto).toHaveBeenCalledWith('p1', { tags: ['sunset', 'harbour'] });
    expect(box.value).toBe('');
  });

  it('adds one with Enter too, and never twice (whatever its capitals)', async () => {
    updatePhoto.mockResolvedValue({ photo: { id: 'p1', tags: ['sunset', 'beach'] } });
    render(<PhotoTagList photo={photo(['sunset'])} canEdit />);
    const box = screen.getByLabelText('A new tag');
    fireEvent.change(box, { target: { value: 'beach' } });
    fireEvent.keyDown(box, { key: 'Enter' });
    await waitFor(() => expect(updatePhoto).toHaveBeenCalledWith('p1', { tags: ['sunset', 'beach'] }));
    updatePhoto.mockClear();
    fireEvent.change(box, { target: { value: 'SUNSET' } });
    fireEvent.keyDown(box, { key: 'Enter' });
    expect(updatePhoto).not.toHaveBeenCalled();
    expect(box.value).toBe('');
  });

  it('takes a tag off with its cross', async () => {
    updatePhoto.mockResolvedValue({ photo: { id: 'p1', tags: ['boat trip'] } });
    render(<PhotoTagList photo={photo(['sunset', 'boat trip'])} canEdit />);
    fireEvent.click(screen.getByLabelText('Take the tag sunset off'));
    await waitFor(() => expect(updatePhoto).toHaveBeenCalledWith('p1', { tags: ['boat trip'] }));
  });

  it('says why a save failed, and keeps what was typed', async () => {
    updatePhoto.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'A photo can have up to 20 tags, each a short line of text.' }));
    render(<PhotoTagList photo={photo([])} canEdit />);
    expect(screen.getByText('No tags yet.')).toBeTruthy();
    fireEvent.change(screen.getByLabelText('A new tag'), { target: { value: 'sunset' } });
    fireEvent.click(screen.getByLabelText('Add this tag'));
    expect((await screen.findByRole('alert')).textContent).toBe('A photo can have up to 20 tags, each a short line of text.');
    expect(screen.getByLabelText('A new tag').value).toBe('sunset');
  });

  it('takes no more once it has 20', () => {
    render(<PhotoTagList photo={photo(Array.from({ length: 20 }, (_, i) => `t${i}`))} canEdit />);
    expect(screen.queryByLabelText('A new tag')).toBeNull();
    expect(screen.getByText('That’s 20, the most one photo can have.')).toBeTruthy();
  });
});
