import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PhotoDetailsDialog from '@/components/photos/PhotoDetailsDialog';

vi.mock('@/components/photos/PhotoEditForm', () => ({
  default: ({ onSaved, onCancel }) => (
    <div data-edit-form>
      <button type='button' onClick={() => onSaved({ id: 'p1', caption: 'Renamed' })}>
        Save edit
      </button>
      <button type='button' onClick={onCancel}>
        Cancel edit
      </button>
    </div>
  ),
}));
vi.mock('@/components/photos/PhotoLandmarkList', () => ({
  default: ({ canEdit }) => <div data-landmark-list={canEdit ? 'edit' : 'view'} />,
}));
vi.mock('@/components/photos/PhotoTagList', () => ({
  default: ({ canEdit }) => <div data-tag-list={canEdit ? 'edit' : 'view'} />,
}));

const photo = { id: 'p1', caption: 'Lanterns at dusk', countryCode: 'VN', takenAt: '2020-02-21T12:00:00Z', hidden: true };

const open = (props = {}) => {
  const handlers = { onChanged: vi.fn(), onSaved: vi.fn(), onClose: vi.fn() };
  render(<PhotoDetailsDialog photo={photo} {...handlers} {...props} />);
  return handlers;
};

beforeEach(() => vi.clearAllMocks());

// 17 Dec 2026, the user's wish: "get rid of all the stuff on the right hand side. have all the info
// open when you press the edit button in a new modal over the top"
describe('PhotoDetailsDialog', () => {
  it('gives an editor the edit form at once, then the landmarks and tags to change', () => {
    open({ canEdit: true });
    const dialog = screen.getByRole('dialog', { name: 'Edit this photo' });
    const parts = [...dialog.querySelector('[data-photo-details]').children];
    expect(parts[0].hasAttribute('data-edit-form')).toBe(true);
    expect(dialog.querySelector('[data-landmark-list]').getAttribute('data-landmark-list')).toBe('edit');
    expect(dialog.querySelector('[data-tag-list]').getAttribute('data-tag-list')).toBe('edit');
    // The form has the date and the country: they aren't said twice
    expect(screen.queryByText('Vietnam')).toBeNull();
    expect(dialog.querySelector('[data-photo-caption]')).toBeNull();
  });

  it('saves and closes through the viewer, and Cancel only closes', () => {
    const { onSaved, onClose } = open({ canEdit: true });
    fireEvent.click(screen.getByText('Save edit'));
    expect(onSaved).toHaveBeenCalledWith({ id: 'p1', caption: 'Renamed' });
    fireEvent.click(screen.getByText('Cancel edit'));
    expect(onClose).toHaveBeenCalled();
  });

  it('tells anyone else about it, nothing to change', () => {
    open();
    const dialog = screen.getByRole('dialog', { name: 'About this photo' });
    expect(dialog.querySelector('[data-edit-form]')).toBeNull();
    expect(dialog.querySelector('[data-photo-caption]').textContent).toBe('Lanterns at dusk');
    expect(screen.getByText('21 Feb 2020')).toBeTruthy();
    expect(screen.getByText('Vietnam')).toBeTruthy();
    expect(screen.getByText('Hidden from viewers')).toBeTruthy();
    expect(dialog.querySelector('[data-landmark-list]').getAttribute('data-landmark-list')).toBe('view');
    expect(dialog.querySelector('[data-tag-list]').getAttribute('data-tag-list')).toBe('view');
  });

  it('tells an editor not verified yet why they can’t change it', () => {
    open({ canEdit: true, locked: true });
    const dialog = screen.getByRole('dialog', { name: 'About this photo' });
    expect(dialog.querySelector('[data-edit-form]')).toBeNull();
    expect(dialog.textContent).toMatch(/change or delete photos/);
  });

  it('gives a video its length and no landmarks', () => {
    open({ canEdit: true, photo: { id: 'v1', kind: 'VIDEO', durationS: 42 } });
    const dialog = screen.getByRole('dialog', { name: 'Edit this video' });
    expect(screen.getByText('0:42')).toBeTruthy();
    expect(dialog.querySelector('[data-landmark-list]')).toBeNull();
  });
});
