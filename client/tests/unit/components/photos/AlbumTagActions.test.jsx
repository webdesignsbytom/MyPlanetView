// The chosen tag's rename and delete, for the map's editors (components/photos/AlbumTagActions.jsx;
// docs/API.md "Photo tags and search")
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import AlbumTagActions from '@/components/photos/AlbumTagActions';
import { deletePhotoTag, renamePhotoTag } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ renamePhotoTag: vi.fn(), deletePhotoTag: vi.fn() }));

const TAGS = [{ tag: 'Dusk', count: 3 }];
let onChanged;
beforeEach(() => {
  vi.clearAllMocks();
  onChanged = vi.fn();
  renamePhotoTag.mockResolvedValue({ tag: 'Dusk', photos: 3, tags: TAGS });
  deletePhotoTag.mockResolvedValue({ photos: 3, tags: [] });
});

const renameBox = () => screen.getByLabelText('New name');

describe('AlbumTagActions', () => {
  it('renames the tag across the map', async () => {
    render(<AlbumTagActions mapId='m1' tag='golden hour' count={3} onChanged={onChanged} />);
    fireEvent.click(screen.getByText('Rename tag'));
    expect(renameBox().value).toBe('golden hour');
    fireEvent.change(renameBox(), { target: { value: ' Dusk ' } });
    await act(async () => fireEvent.click(screen.getByText('Save')));
    expect(renamePhotoTag).toHaveBeenCalledWith('m1', 'golden hour', 'Dusk');
    expect(onChanged).toHaveBeenCalledWith({ tag: 'Dusk', photos: 3, tags: TAGS }, { renamed: 'Dusk' });
    expect(screen.queryByLabelText('New name')).toBeNull();
  });

  it('sends nothing for the same name, and says when renaming fails', async () => {
    render(<AlbumTagActions mapId='m1' tag='sunset' onChanged={onChanged} />);
    fireEvent.click(screen.getByText('Rename tag'));
    await act(async () => fireEvent.click(screen.getByText('Save')));
    expect(renamePhotoTag).not.toHaveBeenCalled();
    renamePhotoTag.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Give the tag’s name and its new name, each up to 30 characters.' }));
    fireEvent.click(screen.getByText('Rename tag'));
    fireEvent.change(renameBox(), { target: { value: 'x' } });
    await act(async () => fireEvent.click(screen.getByText('Save')));
    expect(screen.getByRole('alert').textContent).toBe('Give the tag’s name and its new name, each up to 30 characters.');
    expect(onChanged).not.toHaveBeenCalled();
  });

  it('deletes it after asking, saying how many photos it comes off', async () => {
    render(<AlbumTagActions mapId='m1' tag='sunset' count={3} onChanged={onChanged} />);
    fireEvent.click(screen.getByText('Delete tag'));
    const dialog = document.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain('Delete this tag?');
    expect(dialog.textContent).toContain('“sunset” comes off 3 photos. The photos themselves stay.');
    const confirm = [...dialog.querySelectorAll('button')].find((b) => b.textContent === 'Delete tag');
    await act(async () => fireEvent.click(confirm));
    expect(deletePhotoTag).toHaveBeenCalledWith('m1', 'sunset');
    expect(onChanged).toHaveBeenCalledWith({ photos: 3, tags: [] }, { removed: true });
  });
});
