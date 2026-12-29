import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import PhotoViewer from '@/components/photos/PhotoViewer';
import { deletePhoto, getPhoto } from '@/api/travelApi';
import usePhotoPage from '@/hooks/usePhotoPage';

vi.mock('@/api/travelApi', () => ({ deletePhoto: vi.fn(), getPhoto: vi.fn() }));
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
// The edit form holds the landmarks and tags (19 Dec 2026): `landmarks` false for a video
vi.mock('@/components/photos/PhotoEditForm', () => ({
  default: ({ photo, landmarks, onSaved, onCancel, children }) => (
    <div data-edit-form data-tags={(photo.tags || []).join(',')} data-landmarks={String(landmarks)}>
      {children}
      <button type='button' onClick={() => onSaved({ id: 'p2', caption: 'Renamed' })}>
        Save edit
      </button>
      <button type='button' onClick={onCancel}>
        Cancel edit
      </button>
    </div>
  ),
}));
// To read, for anyone who can't edit
vi.mock('@/components/photos/PhotoLandmarkList', () => ({
  default: () => <div data-landmark-list='view' />,
}));
vi.mock('@/components/photos/PhotoTagList', () => ({
  default: ({ photo }) => <div data-tag-list='view' data-tags={(photo.tags || []).join(',')} />,
}));
vi.mock('@/components/photos/VideoPlayer', () => ({
  default: ({ photo, onRefresh }) => (
    <div data-video-player={photo.videoState}>
      <button type='button' onClick={onRefresh}>
        Check now
      </button>
    </div>
  ),
}));
vi.mock('@/components/plans/HouseSlotCard', () => ({
  default: ({ card, fill }) => <a data-house-card={card.house} data-fill={fill ? '' : undefined} href='/gifts' />,
}));
vi.mock('@/components/photos/PhotoAlbumViewer', () => ({
  default: ({ index, photos, adverts, onClose }) => (
    <div data-album-viewer={index} data-count={photos.length} data-adverts={adverts?.every ?? ''}>
      <button type='button' onClick={onClose}>
        Close album
      </button>
    </div>
  ),
}));

const twelve = Array.from({ length: 12 }, (_, i) => ({
  id: `p${i + 1}`,
  caption: `Photo ${i + 1}`,
  displayUrl: `/d/${i + 1}.jpg`,
  thumbUrl: `/t/${i + 1}.jpg`,
}));

// The details dialog over the viewer: an editor's from Edit, anyone else's from the info button
const openDetails = (name = 'About this photo') => {
  fireEvent.click(screen.getByLabelText(name));
  return screen.getByRole('dialog', { name });
};

const pageOf = (photos, extra = {}) => ({ photos, nextCursor: null, loadMore: vi.fn(), ...extra });

// jsdom has no PointerEvent, so fireEvent would send a plain Event without the position
class FakePointerEvent extends MouseEvent {
  constructor(type, init = {}) {
    super(type, init);
    this.pointerType = init.pointerType ?? '';
  }
}

beforeEach(() => {
  vi.clearAllMocks();
  vi.stubGlobal('PointerEvent', FakePointerEvent);
  usePhotoPage.mockReturnValue(pageOf([]));
  getPhoto.mockImplementation((id) => Promise.resolve({ photo: { id, countryCode: 'FR', takenAt: '2024-05-01T10:00:00Z' } }));
});

const open = (props = {}) => {
  const onClose = vi.fn();
  render(<PhotoViewer photoId='p2' photo={twelve[1]} list={{ photos: twelve }} onClose={onClose} {...props} />);
  return { onClose };
};

describe('PhotoViewer', () => {
  it('opens at once with the photo it was given, over its thumbnail', () => {
    getPhoto.mockReturnValue(new Promise(() => {}));
    open();
    const img = screen.getByAltText('Photo 2');
    expect(img.getAttribute('src')).toBe('/d/2.jpg');
    expect(img.getAttribute('style')).toContain('/t/2.jpg');
    expect(screen.queryByText('Opening photo…')).toBeNull();
  });

  // 21 Dec 2026, the user's report: photos "keep seeming to try to resize after loading … blurry or
  // cropped or load a smaller version over the top": the thumbnail stayed behind the photo
  it('lets the thumbnail go once the photo has loaded', () => {
    getPhoto.mockReturnValue(new Promise(() => {}));
    open();
    const img = screen.getByAltText('Photo 2');
    fireEvent.load(img);
    expect(img.style.backgroundImage).toBe('');
    expect(img.hasAttribute('data-photo-loaded')).toBe(true);
  });

  it('keeps the gallery’s link it has loaded when the photo’s own reply brings a fresh one, and uses that if the first fails', async () => {
    getPhoto.mockImplementation((id) => Promise.resolve({ photo: { id, countryCode: 'FR', displayUrl: `/fresh/${id}.jpg`, thumbUrl: `/fresh-t/${id}.jpg` } }));
    open();
    const img = screen.getByAltText('Photo 2');
    fireEvent.load(img);
    await waitFor(() => expect(getPhoto).toHaveBeenCalledWith('p2', { shareCode: undefined }));
    await act(async () => {});
    // Nothing loads again, nothing goes under it
    expect(img.getAttribute('src')).toBe('/d/2.jpg');
    expect(img.style.backgroundImage).toBe('');
    fireEvent.error(img);
    expect(img.getAttribute('src')).toBe('/fresh/p2.jpg');
  });

  it('shows a spinner when opened by id alone, until the photo arrives', async () => {
    let resolve;
    getPhoto.mockReturnValue(new Promise((r) => (resolve = r)));
    open({ photo: null, list: null });
    expect(screen.getByText('Opening photo…')).toBeTruthy();
    await act(async () => resolve({ photo: { id: 'p2', caption: 'From the stamp', displayUrl: '/d.jpg' } }));
    expect(screen.getByAltText('From the stamp')).toBeTruthy();
  });

  it('says why a photo opened by id couldn’t be opened', async () => {
    getPhoto.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Gone.' }));
    open({ photo: null, list: null });
    expect(await screen.findByText('Gone.')).toBeTruthy();
  });

  it('adds the details from the photo’s own reply, in the dialog its info button opens', async () => {
    open();
    await waitFor(() => expect(getPhoto).toHaveBeenCalledWith('p2', { shareCode: undefined }));
    // Nothing but the photo and its buttons in the viewer
    expect(screen.queryByText('France')).toBeNull();
    expect(document.querySelector('[data-photo-viewer] [data-photo-details]')).toBeNull();
    openDetails();
    expect(await screen.findByText('France')).toBeTruthy();
    expect(screen.getByText('1 May 2024')).toBeTruthy();
  });

  it('steps through the gallery with Previous and Next, saying “2 of 12”', () => {
    open();
    expect(screen.getByText('2 of 12')).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Next photo'));
    expect(screen.getByText('3 of 12')).toBeTruthy();
    expect(screen.getByAltText('Photo 3')).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Previous photo'));
    fireEvent.click(screen.getByLabelText('Previous photo'));
    expect(screen.getByText('1 of 12')).toBeTruthy();
    expect(screen.getByLabelText('Previous photo').disabled).toBe(true);
  });

  it('switches Next off at the end of the gallery', () => {
    open({ photoId: 'p12', photo: twelve[11] });
    expect(screen.getByText('12 of 12')).toBeTruthy();
    expect(screen.getByLabelText('Next photo').disabled).toBe(true);
  });

  it('steps with the arrow keys, but not from inside a field', () => {
    open();
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(screen.getByText('3 of 12')).toBeTruthy();
    fireEvent.keyDown(document, { key: 'ArrowLeft' });
    expect(screen.getByText('2 of 12')).toBeTruthy();
    const input = document.createElement('input');
    document.body.appendChild(input);
    fireEvent.keyDown(input, { key: 'ArrowRight' });
    expect(screen.getByText('2 of 12')).toBeTruthy();
    input.remove();
  });

  it('steps with a swipe across the photo, which isn’t also a tap', () => {
    open();
    const photo = screen.getByLabelText('Show Photo 2 full screen');
    fireEvent.pointerDown(photo, { pointerType: 'touch', clientX: 300, clientY: 100 });
    fireEvent.pointerUp(photo, { pointerType: 'touch', clientX: 100, clientY: 110 });
    fireEvent.click(photo);
    expect(screen.getByText('3 of 12')).toBeTruthy();
    expect(document.querySelector('[data-album-viewer]')).toBeNull();
  });

  it('shows the photo full screen on a tap, over the same list', () => {
    open();
    fireEvent.click(screen.getByLabelText('Show Photo 2 full screen'));
    const album = document.querySelector('[data-album-viewer]');
    expect(album.getAttribute('data-album-viewer')).toBe('1');
    expect(album.getAttribute('data-count')).toBe('12');
    fireEvent.click(screen.getByText('Close album'));
    expect(document.querySelector('[data-album-viewer]')).toBeNull();
  });

  // 17 Dec 2026, the user's report: "why does it have 24+ images instead of the total number"
  it('counts the whole gallery once its first page has said how many it holds', () => {
    usePhotoPage.mockReturnValue(pageOf(twelve.slice(0, 4), { nextCursor: 'c2', total: 37 }));
    render(<PhotoViewer photoId='p2' photo={twelve[1]} list={{ filters: { mapId: 'm1' } }} onClose={() => {}} />);
    expect(screen.getByText('2 of 37')).toBeTruthy();
    // Full screen says it too
    fireEvent.click(screen.getByLabelText('Show Photo 2 full screen'));
    expect(document.querySelector('[data-album-viewer]')).toBeTruthy();
  });

  it('pages a gallery list on near its end, and counts it as “or more” until it knows how many', () => {
    const loadMore = vi.fn();
    usePhotoPage.mockReturnValue(pageOf(twelve.slice(0, 4), { nextCursor: 'c2', loadMore }));
    render(<PhotoViewer photoId='p2' photo={twelve[1]} list={{ filters: { mapId: 'm1' } }} onClose={() => {}} />);
    expect(usePhotoPage).toHaveBeenCalledWith({ mapId: 'm1', enabled: true, refresh: false });
    expect(screen.getByText('2 of 4+')).toBeTruthy();
    expect(loadMore).toHaveBeenCalled();
  });

  it('gives a viewer no editing: an info button, its details there to read', async () => {
    open();
    await waitFor(() => expect(getPhoto).toHaveBeenCalled());
    expect(screen.queryByLabelText('Edit this photo')).toBeNull();
    expect(screen.queryByLabelText('Delete this photo')).toBeNull();
    expect(document.querySelector('[data-photo-download]')).toBeNull();
    expect([...document.querySelector('[data-photo-actions]').children].map((b) => b.getAttribute('aria-label'))).toEqual(['About this photo']);
    const about = openDetails();
    expect(about.querySelector('[data-edit-form]')).toBeNull();
    expect(about.querySelector('[data-landmark-list]').getAttribute('data-landmark-list')).toBe('view');
    expect(about.querySelector('[data-tag-list]').getAttribute('data-tag-list')).toBe('view');
  });

  // 17 Dec 2026, the user's wish: "have all the info open when you press the edit button in a new
  // modal over the top"
  it('lets an editor edit in a dialog over the viewer, the form open at once, keeping the saved change', async () => {
    const onChanged = vi.fn();
    open({ canEdit: true, onChanged });
    expect(document.querySelector('[data-edit-form]')).toBeNull();
    const edit = openDetails('Edit this photo');
    // The viewer's dialog stays underneath, the details dialog inside it, over it
    expect(screen.getAllByRole('dialog')).toHaveLength(2);
    expect(edit.querySelector('[data-edit-form]')).toBeTruthy();
    // Its landmarks and tags are in the form, saved with it (19 Dec 2026), not lists of their own
    expect(edit.querySelector('[data-edit-form]').getAttribute('data-landmarks')).toBe('true');
    expect(edit.querySelector('[data-landmark-list]')).toBeNull();
    expect(edit.querySelector('[data-tag-list]')).toBeNull();
    // The arrow keys don't step the photo under it
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(screen.getByText('2 of 12')).toBeTruthy();
    fireEvent.click(screen.getByText('Save edit'));
    expect(onChanged).toHaveBeenCalledWith({ id: 'p2', caption: 'Renamed' });
    // Saved, it closes, the change kept
    expect(screen.queryByRole('dialog', { name: 'Edit this photo' })).toBeNull();
    expect(screen.getByAltText('Renamed')).toBeTruthy();
  });

  it('closes the edit dialog on Cancel, changing nothing', () => {
    const onChanged = vi.fn();
    open({ canEdit: true, onChanged });
    openDetails('Edit this photo');
    fireEvent.click(screen.getByText('Cancel edit'));
    expect(screen.queryByRole('dialog', { name: 'Edit this photo' })).toBeNull();
    expect(onChanged).not.toHaveBeenCalled();
    expect(screen.getByAltText('Photo 2')).toBeTruthy();
  });

  it('deletes only after asking, then closes', async () => {
    deletePhoto.mockResolvedValue({});
    const onDeleted = vi.fn();
    const { onClose } = open({ canEdit: true, onDeleted });
    // A small dialog in the middle of the screen asks (15 Dec 2026, the user's wish)
    fireEvent.click(screen.getByLabelText('Delete this photo'));
    expect(screen.getByText('Delete this photo?')).toBeTruthy();
    expect(document.activeElement.textContent).toBe('Cancel');
    fireEvent.click(screen.getByText('Cancel'));
    expect(screen.queryByText('Delete this photo?')).toBeNull();
    expect(deletePhoto).not.toHaveBeenCalled();
    fireEvent.click(screen.getByLabelText('Delete this photo'));
    fireEvent.click(screen.getByText('Delete'));
    await waitFor(() => expect(onClose).toHaveBeenCalled());
    expect(deletePhoto).toHaveBeenCalledWith('p2');
    expect(onDeleted).toHaveBeenCalledWith('p2');
  });

  it('says why a delete failed, and stays open', async () => {
    deletePhoto.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Not now.' }));
    const { onClose } = open({ canEdit: true });
    fireEvent.click(screen.getByLabelText('Delete this photo'));
    fireEvent.click(screen.getByText('Delete'));
    expect(await screen.findByText('Not now.')).toBeTruthy();
    expect(onClose).not.toHaveBeenCalled();
  });

  it('locks an unverified editor out of changes, saying why, but keeps the download', async () => {
    getPhoto.mockResolvedValue({ photo: { id: 'p2', originalUrl: '/o.jpg', bestCopy: 'PRINT' } });
    open({ canEdit: true, locked: true });
    expect(await screen.findByLabelText('Download print copy')).toBeTruthy();
    expect(screen.queryByLabelText('Edit this photo')).toBeNull();
    expect(screen.queryByLabelText('Delete this photo')).toBeNull();
    // Told why in the details its info button opens: nothing under the photo
    expect(document.querySelector('[data-photo-note]')).toBeNull();
    const about = openDetails();
    expect(about.textContent).toMatch(/change or delete photos/);
    expect(about.querySelector('[data-landmark-list]').getAttribute('data-landmark-list')).toBe('view');
  });

  // Saved where it is, never opened in a new tab (17 Dec 2026, the user's report: "Download
  // original" only opened the photo; the server signs the link "attachment")
  it('offers the original to download', async () => {
    getPhoto.mockResolvedValue({ photo: { id: 'p2', originalUrl: '/o.jpg', bestCopy: 'ORIGINAL' } });
    open({ canEdit: true });
    const link = await screen.findByLabelText('Download original');
    expect(link.tagName).toBe('A');
    expect(link.getAttribute('href')).toBe('/o.jpg');
    expect(link.hasAttribute('download')).toBe(true);
    expect(link.hasAttribute('target')).toBe(false);
  });

  // 15 Dec 2026, the user's wishes for the photo viewer's look
  it('has no title row: the title is for screen readers, the close stamp alone in the corner', () => {
    const { onClose } = open();
    const dialog = document.querySelector('[role="dialog"]');
    const heading = document.getElementById(dialog.getAttribute('aria-labelledby'));
    expect(heading.textContent).toBe('Photo 2');
    expect(heading.className).toContain('sr-only');
    expect(dialog.querySelector('header')).toBeNull();
    const close = dialog.querySelector('[data-modal-close] button');
    expect(close.getAttribute('aria-label')).toBe('Close');
    fireEvent.click(close);
    expect(onClose).toHaveBeenCalled();
  });

  it('shows the date once, and a caption with the details', async () => {
    getPhoto.mockImplementation((id) => Promise.resolve({ photo: { id, countryCode: 'FR', takenAt: '2024-05-01T10:00:00Z' } }));
    open({ photo: { id: 'p2', displayUrl: '/d/2.jpg', takenAt: '2024-05-01T10:00:00Z' }, list: { photos: [] } });
    await waitFor(() => expect(getPhoto).toHaveBeenCalled());
    const about = openDetails();
    await screen.findByText('France');
    expect(screen.getAllByText('1 May 2024')).toHaveLength(1);
    expect(about.querySelector('[data-photo-caption]')).toBeNull();
    fireEvent.click(screen.getAllByLabelText('Close').at(-1));
    // A caption is the details' first line
    render(<PhotoViewer photoId='p5' photo={twelve[4]} list={{ photos: twelve }} onClose={vi.fn()} />);
    fireEvent.click(screen.getAllByLabelText('About this photo').at(-1));
    expect(screen.getAllByText('Photo 5').some((el) => el.hasAttribute('data-photo-caption'))).toBe(true);
  });

  it('puts no paper behind the picture', () => {
    open();
    const button = screen.getByLabelText('Show Photo 2 full screen');
    expect(button.className).not.toMatch(/\b(bg|border|shadow)-/);
  });

  // 17 Dec 2026, the user's wishes: "we need to stop having all this empty space", then "i dont want
  // the image container changing size … add a black background to the photo area"
  it('shows each photo in one photo area, the same size for every photo, on black, as big as it fits', () => {
    open();
    const area = document.querySelector('[data-photo-stage-box]');
    const size = area.className;
    for (const name of ['bg-photo-stage', 'rounded-lg', 'overflow-hidden', 'h-[calc(100dvh_-_5.25rem_-_2px)]', 'sideways:h-[calc(100dvh_-_4.75rem_-_2px)]', 'nophone:h-[calc(100dvh_-_8.25rem_-_2px)]', 'w-[calc(100vw_-_2rem_-_2px)]', 'nophone:w-[min(100rem,calc(100vw_-_4rem_-_2px))]'])
      expect(size).toContain(name);
    expect(area.getAttribute('style')).toBeNull();
    const picture = document.querySelector('[data-photo-picture]');
    for (const name of ['size-full', 'object-contain', 'bg-contain']) expect(picture.className).toContain(name);
    // The thumbnail under it is contained as the photo is: nothing shows round it
    expect(picture.className).not.toContain('bg-cover');
    // Nothing about the photo changes the area
    fireEvent.click(screen.getByLabelText('Next photo'));
    expect(document.querySelector('[data-photo-stage-box]')).toBe(area);
    expect(area.className).toBe(size);
    expect(document.querySelector('[role="dialog"]').className).not.toContain('max-w-6xl');
  });

  it('shows a failure over the photo’s foot, never changing its size', async () => {
    deletePhoto.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Not now.' }));
    open({ canEdit: true });
    fireEvent.click(screen.getByLabelText('Delete this photo'));
    fireEvent.click(screen.getByText('Delete'));
    await screen.findByText('Not now.');
    const note = document.querySelector('[data-photo-note]');
    expect(note.parentElement.hasAttribute('data-photo-stage-box')).toBe(true);
    expect(note.className).toContain('absolute');
  });

  // 15 Dec 2026, the user's wish: "move the left and right and count number arrows to the left
  // hand side. and on the right hand side of the bottom part under the image lets have these 3
  // buttons from the top"
  it('puts Previous, the count and Next on the left under the photo, and its own buttons on the right', () => {
    open({ canEdit: true });
    const controls = document.querySelector('[data-photo-controls]');
    const box = document.querySelector('[data-photo-stage-box]');
    expect(box.compareDocumentPosition(controls) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(controls.firstElementChild.hasAttribute('data-photo-steps')).toBe(true);
    expect([...controls.firstElementChild.querySelectorAll('button')].map((b) => b.getAttribute('aria-label'))).toEqual(['Previous photo', 'Next photo']);
    expect(controls.firstElementChild.textContent).toBe('2 of 12');
    const actions = controls.lastElementChild;
    expect(actions.hasAttribute('data-photo-actions')).toBe(true);
    expect([...actions.children].map((b) => b.getAttribute('aria-label'))).toEqual(['Edit this photo', 'Download', 'Delete this photo']);
    // Nothing beside the photo or above it (17 Dec 2026, the user's wish)
    expect(document.querySelector('[data-photo-details]')).toBeNull();
    expect(document.querySelector('[data-photo-viewer]').children).toHaveLength(2);
  });

  // 19 Dec 2026, the user's wish: "on large screens where we have space add the caption if there is one"
  it('puts its caption in the row under the photo, between the steps and its buttons, from lg only', () => {
    getPhoto.mockReturnValue(new Promise(() => {}));
    open({ canEdit: true });
    const controls = document.querySelector('[data-photo-controls]');
    const caption = controls.children[1];
    expect(caption.hasAttribute('data-photo-row-caption')).toBe(true);
    expect(caption.textContent).toBe('Photo 2');
    expect(caption.getAttribute('title')).toBe('Photo 2');
    // Unseen below lg but still the middle cell (display: none moved the buttons out of their
    // column), on one line cut short when long; read out once, as the dialog's name
    for (const name of ['invisible', 'lg:visible', 'truncate']) expect(caption.className).toContain(name);
    expect(caption.className).not.toMatch(/(^|\s)hidden(\s|$)/);
    expect(controls.lastElementChild.hasAttribute('data-photo-actions')).toBe(true);
    expect(caption.getAttribute('aria-hidden')).toBe('true');
    expect(screen.getByRole('dialog', { name: 'Photo 2' })).toBeTruthy();
    // The next photo's caption in its place
    fireEvent.click(screen.getByLabelText('Next photo'));
    expect(document.querySelector('[data-photo-row-caption]').textContent).toBe('Photo 3');
  });

  // 19 Dec 2026, the user's wish: "always capitalise the first letter of the caption"
  it('shows a caption typed in lower case with a capital first letter', () => {
    getPhoto.mockReturnValue(new Promise(() => {}));
    open({ photo: { id: 'p2', displayUrl: '/d/2.jpg', caption: 'saffs sadasd' }, list: { photos: [] } });
    expect(document.querySelector('[data-photo-row-caption]').textContent).toBe('Saffs sadasd');
    expect(screen.getByRole('dialog', { name: 'Saffs sadasd' })).toBeTruthy();
    expect(document.querySelector('[data-photo-picture]').getAttribute('alt')).toBe('Saffs sadasd');
  });

  it('leaves the row’s middle empty for a photo with no caption', () => {
    getPhoto.mockReturnValue(new Promise(() => {}));
    open({ photo: { id: 'p2', displayUrl: '/d/2.jpg' }, list: { photos: [] } });
    expect(document.querySelector('[data-photo-row-caption]')).toBeNull();
    expect(document.querySelector('[data-photo-controls]').children).toHaveLength(3);
  });

  it('keeps its own buttons on the right with one photo, no steps', () => {
    open({ canEdit: true, list: { photos: [] } });
    const controls = document.querySelector('[data-photo-controls]');
    expect(controls.querySelector('[data-photo-steps]')).toBeNull();
    expect(controls.lastElementChild.hasAttribute('data-photo-actions')).toBe(true);
  });

  // 15 Dec 2026, the user's wish: "display and image tags and allow people to add new tags"
  it('shows its tags in the edit dialog, for an editor to change', async () => {
    getPhoto.mockResolvedValue({ photo: { id: 'p2', tags: ['sunset'] } });
    open({ canEdit: true });
    await waitFor(() => expect(getPhoto).toHaveBeenCalled());
    expect(document.querySelector('[data-tag-list]')).toBeNull();
    openDetails('Edit this photo');
    // In its edit form, which has them from the photo's own reply
    await waitFor(() => expect(document.querySelector('[data-photo-details] [data-edit-form]').getAttribute('data-tags')).toBe('sunset'));
    expect(document.querySelector('[data-tag-list]')).toBeNull();
  });

  it('shows a viewer the tags without changing them', () => {
    open({ canEdit: false });
    openDetails();
    expect(document.querySelector('[data-tag-list]').getAttribute('data-tag-list')).toBe('view');
  });

  it('fetches the photos either side ahead, so a step finds its details there', async () => {
    open();
    await waitFor(() => expect(getPhoto.mock.calls.map(([id]) => id).sort()).toEqual(['p1', 'p2', 'p3']));
    fireEvent.click(screen.getByLabelText('Next photo'));
    await waitFor(() => expect(getPhoto.mock.calls.map(([id]) => id)).toContain('p4'));
    // Each once
    expect(getPhoto.mock.calls.filter(([id]) => id === 'p3')).toHaveLength(1);
  });

  it('keeps its buttons in place on a step: the same buttons, the download there before its link', async () => {
    let answer;
    getPhoto.mockImplementation((id) => (id === 'p2' ? new Promise((resolve) => (answer = resolve)) : Promise.resolve({ photo: { id, originalUrl: `/o/${id}.jpg` } })));
    open({ canEdit: true });
    const row = document.querySelector('[data-photo-actions]');
    // Before the photo's own reply: the download there, switched off
    expect([...row.children].map((b) => b.getAttribute('aria-label'))).toEqual(['Edit this photo', 'Download', 'Delete this photo']);
    expect(row.querySelector('[data-photo-download]').disabled).toBe(true);
    await act(async () => answer({ photo: { id: 'p2', originalUrl: '/o/p2.jpg', bestCopy: 'ORIGINAL' } }));
    expect([...row.children].map((b) => b.getAttribute('aria-label'))).toEqual(['Edit this photo', 'Download original', 'Delete this photo']);
    const edit = screen.getByLabelText('Edit this photo');
    const next = screen.getByLabelText('Next photo');
    // p3's reply came ahead: its link at once, and nothing drawn afresh
    fireEvent.click(next);
    expect(screen.getByText('3 of 12')).toBeTruthy();
    expect(screen.getByLabelText('Edit this photo')).toBe(edit);
    expect(screen.getByLabelText('Next photo')).toBe(next);
    expect(row.querySelector('[data-photo-download]').getAttribute('href')).toBe('/o/p3.jpg');
  });

  // 10 Dec 2026, the user's wish: photos "tagged as a bucket list item"
  it('names the bucket list things a photo is of, once its own reply says so', async () => {
    getPhoto.mockResolvedValue({
      photo: { id: 'p2', countryCode: 'IT', bucketItems: [{ id: 'b1', title: 'Ride a gondola in Venice' }, { id: 'b2', title: 'Eat gelato every day' }] },
    });
    open();
    openDetails();
    await screen.findByText('Italy');
    expect(document.querySelector('[data-photo-bucket]').textContent).toBe('Bucket list: Ride a gondola in Venice, Eat gelato every day');
  });

  it('has no bucket list line for a photo of nothing on it', async () => {
    open();
    openDetails();
    await screen.findByText('France');
    expect(document.querySelector('[data-photo-bucket]')).toBeNull();
  });

  describe('a video still being prepared', () => {
    afterEach(() => vi.useRealTimers());

    it('plays in the video player, with no landmarks, and checks again every few seconds', async () => {
      vi.useFakeTimers();
      const video = { id: 'v1', kind: 'VIDEO', videoState: 'PROCESSING', durationS: 30 };
      getPhoto.mockResolvedValue({ photo: video });
      const onChanged = vi.fn();
      render(<PhotoViewer photoId='v1' photo={video} list={{ photos: [video] }} canEdit onChanged={onChanged} onClose={() => {}} />);
      await act(async () => {});
      expect(document.querySelector('[data-video-player]').getAttribute('data-video-player')).toBe('PROCESSING');
      // Its length in the edit dialog, and no landmarks there
      fireEvent.click(screen.getByLabelText('Edit this video'));
      expect(screen.getByRole('dialog', { name: 'Edit this video' }).querySelector('[data-landmark-list]')).toBeNull();
      expect(screen.getByText('0:30')).toBeTruthy();
      fireEvent.click(screen.getByText('Cancel edit'));
      getPhoto.mockResolvedValue({ photo: { ...video, videoState: 'READY' } });
      await act(async () => {
        await vi.advanceTimersByTimeAsync(6000);
      });
      expect(onChanged).toHaveBeenCalledWith({ ...video, videoState: 'READY' });
      expect(document.querySelector('[data-video-player]').getAttribute('data-video-player')).toBe('READY');
    });
  });
});

// docs/adverts/PLACEMENTS.md (29 Dec 2026): our advert in the photo's place between the gallery's
// photos, at the same spots ("flicking past the 12th photo, the 24th…")
describe('PhotoViewer adverts', () => {
  const adverts = { every: 2, cardAt: vi.fn(() => ({ house: 'gift' })) };
  const next = () => fireEvent.click(screen.getByLabelText('Next photo'));

  it('shows our advert filling the photo area after every `every` photos, its own buttons gone', () => {
    open({ list: { photos: twelve, adverts } });
    expect(screen.getByAltText('Photo 2')).toBeTruthy();
    next();
    const box = document.querySelector('[data-photo-stage-box] [data-photo-advert]');
    expect(box.querySelector('[data-house-card="gift"]').hasAttribute('data-fill')).toBe(true);
    expect(screen.getByRole('dialog', { name: 'From My Planet View' })).toBeTruthy();
    expect(document.querySelector('[data-photo-about], [data-photo-edit], [data-photo-delete], [data-photo-download]')).toBeNull();
    expect(document.querySelector('[data-photo-row-caption]')).toBeNull();
    // Previous and Next stay
    expect(screen.getByLabelText('Previous photo').disabled).toBe(false);
    next();
    expect(document.querySelector('[data-photo-advert]')).toBeNull();
    expect(screen.getByAltText('Photo 3')).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Previous photo'));
    expect(document.querySelector('[data-photo-advert]')).not.toBeNull();
    fireEvent.click(screen.getByLabelText('Previous photo'));
    expect(screen.getByAltText('Photo 2')).toBeTruthy();
  });

  it('steps past it with the arrow keys', () => {
    open({ list: { photos: twelve, adverts } });
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(document.querySelector('[data-photo-advert]')).not.toBeNull();
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(screen.getByAltText('Photo 3')).toBeTruthy();
  });

  it('hands the gallery’s adverts to full screen', () => {
    open({ list: { photos: twelve, adverts } });
    fireEvent.click(screen.getByLabelText('Show Photo 2 full screen'));
    expect(document.querySelector('[data-album-viewer]').getAttribute('data-adverts')).toBe('2');
  });

  it('has none without the gallery’s adverts', () => {
    open();
    next();
    expect(document.querySelector('[data-photo-advert]')).toBeNull();
    expect(screen.getByAltText('Photo 3')).toBeTruthy();
  });
});
