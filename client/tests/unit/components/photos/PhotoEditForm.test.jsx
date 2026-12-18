import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import PhotoEditForm from '@/components/photos/PhotoEditForm';
import { LandmarkMarksContext } from '@/hooks/useLandmarkMarks';
import { addPhotoLandmark, confirmPhotoLandmark, removePhotoLandmark, updatePhoto } from '@/api/travelApi';
import useLandmarks from '@/hooks/useLandmarks';
import { trackLandmarkMarked } from '@/utils/analytics/siteActions';

vi.mock('@/api/travelApi', () => ({
  updatePhoto: vi.fn(),
  addPhotoLandmark: vi.fn(),
  confirmPhotoLandmark: vi.fn(),
  removePhotoLandmark: vi.fn(),
}));
vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackLandmarkMarked: vi.fn() }));

beforeEach(() => {
  vi.clearAllMocks();
  useLandmarks.mockReturnValue({ landmarks: [] });
});

const PHOTO = { id: 'p1', caption: 'Old caption', countryCode: 'FR', tripId: 't1', takenAt: '2024-05-01T10:00:00Z', hidden: false };
const TRIPS = [
  { id: 't1', title: 'Paris' },
  { id: 't2', title: 'Rome' },
];

describe('PhotoEditForm', () => {
  it('starts from the photo as it is', () => {
    render(<PhotoEditForm photo={PHOTO} trips={TRIPS} onSaved={() => {}} onCancel={() => {}} />);
    expect(screen.getByLabelText('Caption').value).toBe('Old caption');
    expect(screen.getByLabelText('Country').value).toBe('FR');
    expect(screen.getByLabelText('Taken on').value).toBe('2024-05-01');
    expect(screen.getByLabelText('Trip').value).toBe('t1');
    expect(screen.getByLabelText('Hide from viewers (only you and the editors see it)').checked).toBe(false);
  });

  // 19 Dec 2026, the user's wish: "center the checkbox", as the moment form's
  it('centres “Hide from viewers” in the form', () => {
    render(<PhotoEditForm photo={PHOTO} trips={TRIPS} onSaved={() => {}} onCancel={() => {}} />);
    const box = screen.getByLabelText('Hide from viewers (only you and the editors see it)');
    expect(box.parentElement.className).toContain('justify-self-center');
  });

  it('saves the changes, an empty caption as none and the day at noon', async () => {
    const saved = { ...PHOTO, caption: null };
    updatePhoto.mockResolvedValue({ photo: saved });
    const onSaved = vi.fn();
    render(<PhotoEditForm photo={PHOTO} trips={TRIPS} onSaved={onSaved} onCancel={() => {}} />);
    fireEvent.change(screen.getByLabelText('Caption'), { target: { value: '   ' } });
    fireEvent.change(screen.getByLabelText('Trip'), { target: { value: 't2' } });
    fireEvent.change(screen.getByLabelText('Taken on'), { target: { value: '2024-06-02' } });
    fireEvent.click(screen.getByLabelText('Hide from viewers (only you and the editors see it)'));
    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith(saved));
    // Its tags untouched, so none sent: a list not loaded yet would wipe them
    expect(updatePhoto).toHaveBeenCalledWith('p1', {
      caption: null,
      countryCode: 'FR',
      takenAt: '2024-06-02T12:00:00.000Z',
      hidden: true,
      tripId: 't2',
    });
  });

  it('leaves the trip alone where moving between trips isn’t possible', async () => {
    updatePhoto.mockResolvedValue({ photo: PHOTO });
    render(<PhotoEditForm photo={PHOTO} onSaved={() => {}} onCancel={() => {}} />);
    expect(screen.queryByLabelText('Trip')).toBeNull();
    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(updatePhoto).toHaveBeenCalled());
    expect('tripId' in updatePhoto.mock.calls[0][1]).toBe(false);
  });

  it('says why a save failed', async () => {
    updatePhoto.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Too many photos of France.' }));
    render(<PhotoEditForm photo={PHOTO} onSaved={() => {}} onCancel={() => {}} />);
    fireEvent.click(screen.getByText('Save'));
    expect(await screen.findByText('Too many photos of France.')).toBeTruthy();
  });

  it('cancels, saving nothing', () => {
    const onCancel = vi.fn();
    render(<PhotoEditForm photo={{ ...PHOTO, tags: ['sunset'] }} onSaved={() => {}} onCancel={onCancel} />);
    fireEvent.click(screen.getByLabelText('Take the tag sunset off'));
    fireEvent.click(screen.getByText('Cancel'));
    expect(onCancel).toHaveBeenCalled();
    expect(updatePhoto).not.toHaveBeenCalled();
  });
});

// 19 Dec 2026, the user's wish: "having to press the + icon to save a landmark makes no sense. move
// the save and cancel buttons to the bottom and have the save button do all the saving", and "tags
// should be able to be made all at once with comma seperation for each tag"
describe('PhotoEditForm: Save does all the saving', () => {
  const MATCHED = {
    ...PHOTO,
    tags: ['sunset'],
    landmarks: [
      { id: 'eiffel', name: 'Eiffel Tower', confirmed: false, distanceM: 120 },
      { id: 'versailles', name: 'Versailles', confirmed: false, distanceM: 2400 },
    ],
  };

  const open = (photo = MATCHED, props = {}) => {
    const handlers = { onSaved: vi.fn(), onChanged: vi.fn(), onCancel: vi.fn(), onPhotoStamped: vi.fn() };
    render(
      <LandmarkMarksContext.Provider value={{ stamped: new Set(), ticked: new Set(), onToggle: null, onPhotoStamped: handlers.onPhotoStamped }}>
        <PhotoEditForm photo={photo} onSaved={handlers.onSaved} onChanged={handlers.onChanged} onCancel={handlers.onCancel} {...props} />
      </LandmarkMarksContext.Provider>,
    );
    return handlers;
  };

  it('puts the landmarks and tags in the form, and Cancel and Save at its foot', () => {
    open();
    const form = document.querySelector('form');
    const parts = [...form.children];
    const at = (selector) => parts.findIndex((el) => el.matches(selector));
    expect(at('[data-photo-landmark-fields]')).toBeGreaterThan(-1);
    expect(at('[data-photo-tag-fields]')).toBeGreaterThan(at('[data-photo-landmark-fields]'));
    expect(parts.at(-1).hasAttribute('data-photo-edit-buttons')).toBe(true);
    expect([...parts.at(-1).querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Cancel', 'Save']);
  });

  it('saves nothing until Save: a tick, a cross and the tags typed wait for it', async () => {
    const saved = { ...MATCHED, tags: ['sunset', 'beach', 'boat trip'], landmarks: MATCHED.landmarks };
    updatePhoto.mockResolvedValue({ photo: saved });
    const afterRemove = { ...saved, landmarks: [MATCHED.landmarks[0]] };
    const afterConfirm = { ...saved, landmarks: [{ id: 'eiffel', name: 'Eiffel Tower', confirmed: true }] };
    removePhotoLandmark.mockResolvedValue({ photo: afterRemove });
    confirmPhotoLandmark.mockResolvedValue({ photo: afterConfirm });
    const { onSaved, onPhotoStamped } = open();

    fireEvent.click(screen.getByRole('button', { name: 'Remove Versailles' }));
    fireEvent.click(screen.getByRole('button', { name: "That's right: Eiffel Tower" }));
    fireEvent.change(screen.getByLabelText('Add tags, separated by commas'), { target: { value: 'beach, boat trip' } });
    expect(updatePhoto).not.toHaveBeenCalled();
    expect(removePhotoLandmark).not.toHaveBeenCalled();
    expect(confirmPhotoLandmark).not.toHaveBeenCalled();

    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith(afterConfirm));
    // The details and every tag in one request, the one still being typed too
    expect(updatePhoto).toHaveBeenCalledWith('p1', expect.objectContaining({ tags: ['sunset', 'beach', 'boat trip'] }));
    // Then the landmarks, in turn
    expect(removePhotoLandmark).toHaveBeenCalledWith('p1', 'versailles');
    expect(confirmPhotoLandmark).toHaveBeenCalledWith('p1', 'eiffel');
    expect(removePhotoLandmark.mock.invocationCallOrder[0]).toBeGreaterThan(updatePhoto.mock.invocationCallOrder[0]);
    expect(confirmPhotoLandmark.mock.invocationCallOrder[0]).toBeGreaterThan(removePhotoLandmark.mock.invocationCallOrder[0]);
    // The stamp it made told to the map page (its celebration), once saved, and counted once
    expect(onPhotoStamped).toHaveBeenCalledWith('eiffel', afterConfirm);
    expect(onPhotoStamped.mock.invocationCallOrder[0]).toBeGreaterThan(onSaved.mock.invocationCallOrder[0]);
    expect(trackLandmarkMarked).toHaveBeenCalledTimes(1);
    expect(trackLandmarkMarked).toHaveBeenCalledWith('photo');
  });

  it('adds a landmark chosen in the box with Save, no plus button', async () => {
    useLandmarks.mockReturnValue({ landmarks: [{ id: 'arc', name: 'Arc de Triomphe' }] });
    updatePhoto.mockResolvedValue({ photo: { ...PHOTO, landmarks: [] } });
    const added = { ...PHOTO, landmarks: [{ id: 'arc', name: 'Arc de Triomphe', confirmed: true }] };
    addPhotoLandmark.mockResolvedValue({ photo: added });
    const { onSaved, onPhotoStamped } = open({ ...PHOTO, landmarks: [] });
    expect(screen.queryByRole('button', { name: 'Add' })).toBeNull();
    fireEvent.change(screen.getByLabelText('Add a landmark'), { target: { value: 'arc' } });
    expect(addPhotoLandmark).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith(added));
    expect(addPhotoLandmark).toHaveBeenCalledWith('p1', 'arc');
    expect(onPhotoStamped).toHaveBeenCalledWith('arc', added);
  });

  it('drops a landmark chosen in one country when the country changes', async () => {
    useLandmarks.mockReturnValue({ landmarks: [{ id: 'arc', name: 'Arc de Triomphe' }] });
    updatePhoto.mockResolvedValue({ photo: { ...PHOTO, countryCode: 'IT', landmarks: [] } });
    const { onSaved } = open({ ...PHOTO, landmarks: [] });
    fireEvent.change(screen.getByLabelText('Add a landmark'), { target: { value: 'arc' } });
    fireEvent.change(screen.getByLabelText('Country'), { target: { value: 'IT' } });
    expect(useLandmarks).toHaveBeenLastCalledWith('IT', { enabled: true });
    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(addPhotoLandmark).not.toHaveBeenCalled();
  });

  it('keeps what went through when a landmark change fails, and Save again does only what’s left', async () => {
    const saved = { ...MATCHED, landmarks: MATCHED.landmarks };
    updatePhoto.mockResolvedValue({ photo: saved });
    confirmPhotoLandmark.mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    const { onSaved, onChanged, onPhotoStamped } = open();
    fireEvent.click(screen.getByRole('button', { name: "That's right: Eiffel Tower" }));
    fireEvent.click(screen.getByText('Save'));
    expect(await screen.findByText('Offline.')).toBeTruthy();
    expect(onChanged).toHaveBeenCalledWith(saved);
    expect(onSaved).not.toHaveBeenCalled();
    expect(onPhotoStamped).not.toHaveBeenCalled();
    // Again: the confirm, never a second of anything done
    const afterConfirm = { ...saved, landmarks: [{ id: 'eiffel', name: 'Eiffel Tower', confirmed: true }, MATCHED.landmarks[1]] };
    confirmPhotoLandmark.mockResolvedValue({ photo: afterConfirm });
    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith(afterConfirm));
    expect(confirmPhotoLandmark).toHaveBeenCalledTimes(2);
  });

  it('gives a video no landmarks', () => {
    open({ id: 'v1', kind: 'VIDEO' }, { landmarks: false });
    expect(document.querySelector('[data-photo-landmark-fields]')).toBeNull();
    expect(document.querySelector('[data-photo-tag-fields]')).toBeTruthy();
  });
});
