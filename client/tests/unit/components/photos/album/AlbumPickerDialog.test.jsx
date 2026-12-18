// The map's photo album opened over a form to choose its photos (components/photos/album/
// AlbumPickerDialog.jsx; 18 Dec 2026, the user's wish: "if it can open the album container we
// already have in the menu bar that would be great … cutting down on repeated code"): the album's
// own views, every gallery choosing, the choice the form's.
import React, { useState } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import AlbumPickerDialog from '@/components/photos/album/AlbumPickerDialog';
import usePhotoPage from '@/hooks/usePhotoPage';
import usePhotoGroups from '@/hooks/usePhotoGroups';
import usePhotoTags from '@/hooks/usePhotoTags';

vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoGroups', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePhotoTags', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useMediaQuery', () => ({ default: vi.fn(() => false) }));
vi.mock('@/components/photos/album/AlbumSearchBox', () => ({ default: (props) => <div data-stub-search={props.placeholder} /> }));
vi.mock('@/components/photos/album/AlbumFolderView', () => ({ default: (props) => <div data-stub-folders={props.kind} data-trips={props.trips.length} /> }));

const PHOTOS = [
  { id: 'p1', kind: 'PHOTO', countryCode: 'FR', thumbUrl: '/p1.jpg', addedAt: '2026-12-01T10:00:00Z' },
  { id: 'p2', kind: 'PHOTO', countryCode: 'IT', thumbUrl: '/p2.jpg', addedAt: '2026-12-01T10:00:00Z' },
  { id: 'v1', kind: 'VIDEO', countryCode: 'IT', thumbUrl: '/v1.jpg', addedAt: '2026-12-01T10:00:00Z', videoState: 'READY', durationS: 12 },
];

// The picker as a form holds it: the choice in state, every change seen
function Held({ start = [], onChange = () => {}, ...props }) {
  const [chosen, setChosen] = useState(start);
  return (
    <AlbumPickerDialog
      source={{ mapId: 'm1' }}
      chosen={chosen}
      onChange={(next) => {
        setChosen(next);
        onChange(next);
      }}
      max={2}
      fullText='That’s the most: 2.'
      {...props}
    />
  );
}

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.clear();
  usePhotoPage.mockReturnValue({ photos: PHOTOS, loading: false, error: null, nextCursor: null, loadMore: vi.fn(), reload: vi.fn() });
  usePhotoGroups.mockReturnValue({ groups: { total: 3, countries: [], trips: [], months: [] }, loading: false, error: null });
  usePhotoTags.mockReturnValue({ tags: [], loading: false, error: null, setTags: vi.fn() });
});

const tile = (id) => document.querySelector(`[data-album-photo="${id}"]`);

describe('AlbumPickerDialog', () => {
  it('opens the album’s own views over the form, newest added first, each photo to choose', () => {
    render(<Held onClose={vi.fn()} />);
    const dialog = screen.getByRole('dialog', { name: 'Choose your photos' });
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(within(dialog).getByRole('combobox', { name: /show the photos/i })).toBeTruthy();
    expect(dialog.querySelector('[data-stub-search]')).toBeTruthy();
    expect(dialog.querySelector('[data-album-body]').getAttribute('data-album-view')).toBe('added');
    expect(tile('p1').getAttribute('aria-pressed')).toBe('false');
    expect(within(dialog).getByRole('status').textContent).toBe('0 of 2 chosen');
    // A fixed size beyond a phone, whatever the view; the whole screen on a phone
    const body = dialog.querySelector('[data-modal-body]');
    expect(body.className).toContain('nophone:h-[min(80vh,52rem)]');
    expect(dialog.className).toContain('phone:h-full');
  });

  it('chooses and unchooses with a press, up to the most, and the form gets each change', () => {
    const onChange = vi.fn();
    render(<Held start={[{ id: 'p9', thumbUrl: '/p9.jpg' }]} onChange={onChange} onClose={vi.fn()} />);
    fireEvent.click(tile('p1'));
    expect(onChange).toHaveBeenLastCalledWith([
      { id: 'p9', thumbUrl: '/p9.jpg' },
      { id: 'p1', thumbUrl: '/p1.jpg' },
    ]);
    expect(tile('p1').getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByRole('status').textContent).toBe('2 of 2 chosen');
    fireEvent.click(tile('p2'));
    expect(screen.getByRole('alert').textContent).toBe('That’s the most: 2.');
    expect(tile('p2').getAttribute('aria-pressed')).toBe('false');
    fireEvent.click(tile('p1'));
    expect(onChange).toHaveBeenLastCalledWith([{ id: 'p9', thumbUrl: '/p9.jpg' }]);
    expect(screen.queryByRole('alert')).toBeNull();
  });

  it('leaves videos unchosen where only photos go', () => {
    const onChange = vi.fn();
    render(<Held photosOnly onChange={onChange} onClose={vi.fn()} />);
    fireEvent.click(tile('v1'));
    expect(onChange).not.toHaveBeenCalled();
    expect(screen.getByRole('alert').textContent).toBe('Only photos can be chosen here, not videos.');
  });

  it('changes view as the album does, with the map’s trips for their folders', () => {
    render(<Held trips={[{ id: 't1' }]} onClose={vi.fn()} />);
    fireEvent.change(screen.getByRole('combobox', { name: /show the photos/i }), { target: { value: 'trip' } });
    expect(document.querySelector('[data-stub-folders="trip"]').getAttribute('data-trips')).toBe('1');
  });

  it('closes with Done, its close stamp or Escape, the choice kept', () => {
    const onClose = vi.fn();
    render(<Held onClose={onClose} />);
    fireEvent.click(tile('p1'));
    fireEvent.click(screen.getByRole('button', { name: 'Done' }));
    fireEvent.click(screen.getByRole('button', { name: 'Close' }));
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(3);
  });
});
