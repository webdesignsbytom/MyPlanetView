import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PhotoDetailsDialog from '@/components/photos/PhotoDetailsDialog';

// The edit form holds the landmarks and tags, and what's passed in under them (19 Dec 2026)
vi.mock('@/components/photos/PhotoEditForm', () => ({
  default: ({ landmarks, onSaved, onCancel, children }) => (
    <div data-edit-form data-landmarks={String(landmarks)}>
      <div data-edit-extra>{children}</div>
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
  default: () => <div data-landmark-list='view' />,
}));
vi.mock('@/components/photos/PhotoTagList', () => ({
  default: () => <div data-tag-list='view' />,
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
  // 19 Dec 2026, the user's wish: the landmarks and tags saved with the rest, by its Save at the foot
  it('gives an editor the edit form at once, its landmarks and tags in it', () => {
    open({ canEdit: true });
    const dialog = screen.getByRole('dialog', { name: 'Edit this photo' });
    const parts = [...dialog.querySelector('[data-photo-details]').children];
    expect(parts[0].hasAttribute('data-edit-form')).toBe(true);
    expect(parts[0].getAttribute('data-landmarks')).toBe('true');
    // No lists of their own beside it
    expect(dialog.querySelector('[data-landmark-list]')).toBeNull();
    expect(dialog.querySelector('[data-tag-list]')).toBeNull();
    // The form has the date and the country: they aren't said twice
    expect(screen.queryByText('Vietnam')).toBeNull();
    expect(dialog.querySelector('[data-photo-caption]')).toBeNull();
  });

  it('puts the bucket list line in the form, over its buttons', () => {
    open({ canEdit: true, photo: { ...photo, bucketItems: [{ id: 'b1', title: 'See Hoi An' }] } });
    expect(document.querySelector('[data-edit-extra] [data-photo-bucket]').textContent).toBe('Bucket list: See Hoi An');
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

  // 19 Dec 2026, the user's wish: "always capitalise the first letter of the caption"
  it('shows its caption with a capital first letter', () => {
    open({ photo: { ...photo, caption: 'lanterns at dusk' } });
    expect(document.querySelector('[data-photo-caption]').textContent).toBe('Lanterns at dusk');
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
    expect(dialog.querySelector('[data-edit-form]').getAttribute('data-landmarks')).toBe('false');
    expect(dialog.querySelector('[data-landmark-list]')).toBeNull();
  });
});
