// A traveller's passport photo and signature (components/passport/; 25 Nov 2026, the user's
// wish: "improve passport page for user avatars and info")
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import TravellerPhotoDialog from '@/components/passport/TravellerPhotoDialog';
import TravellerSignatureDialog from '@/components/passport/TravellerSignatureDialog';
import { updatePet, updateTravellerPassport } from '@/api/travelApi';
import usePhotoPage from '@/hooks/usePhotoPage';
import { preparePortrait, uploadPortrait } from '@/utils/passport/uploadPortrait';

vi.mock('@/api/travelApi', () => ({ updatePet: vi.fn(), updateTravellerPassport: vi.fn() }));
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
// The browser's drawing and the bucket aren't in jsdom: the upload's own test is uploadPortrait.test.js
vi.mock('@/utils/passport/uploadPortrait', () => ({
  NOT_A_PICTURE: 'Please choose a photo: a JPEG, PNG or WebP picture.',
  preparePortrait: vi.fn(),
  uploadPortrait: vi.fn(),
}));

const PHOTOS = [
  { id: 'p-rome', caption: 'First morning in Rome', thumbUrl: '/rome-t.jpg', displayUrl: '/rome-d.jpg' },
  { id: 'p-hidden', caption: 'Hidden one', thumbUrl: '/h.jpg', hidden: true },
  { id: 'v-1', kind: 'VIDEO', caption: 'A video', thumbUrl: '/v.jpg' },
];
const CHARLIE = { id: 'trav-test', name: 'Charlie', photo: null, signature: null };
const SAVED = { ...CHARLIE, photo: { source: 'MAP', photoId: 'p-rome', url: '/rome-d.jpg', focusX: 0.5, focusY: 0.5, zoom: 1 } };

// jsdom has no PointerEvent, so fireEvent would send a plain Event without the position
class FakePointerEvent extends MouseEvent {
  constructor(type, init = {}) {
    super(type, init);
    this.pointerId = init.pointerId ?? 0;
    this.pointerType = init.pointerType ?? 'mouse';
  }
}

let more;
beforeEach(() => {
  vi.clearAllMocks();
  vi.stubGlobal('PointerEvent', FakePointerEvent);
  more = vi.fn();
  usePhotoPage.mockReturnValue({ photos: PHOTOS, loading: false, error: null, nextCursor: 'c', loadMore: more });
  updateTravellerPassport.mockResolvedValue({ traveller: SAVED });
  preparePortrait.mockResolvedValue({ blob: new Blob(['x'], { type: 'image/webp' }), contentType: 'image/webp', url: 'blob:picked' });
  uploadPortrait.mockResolvedValue('myplanetview/portraits/map-1/face-abc.webp');
  vi.stubGlobal('URL', Object.assign(URL, { revokeObjectURL: vi.fn() }));
});

const button = (text) => screen.getByText(text).closest('button');

describe('TravellerPhotoDialog', () => {
  const open = (traveller = CHARLIE) => {
    const handlers = { onSaved: vi.fn(), onClose: vi.fn() };
    render(<TravellerPhotoDialog mapId='map-1' traveller={traveller} {...handlers} />);
    return handlers;
  };
  const openAlbum = (traveller) => {
    const handlers = open(traveller);
    fireEvent.click(button('Pick from the album'));
    return handlers;
  };

  // 25 Dec 2026, the user's wish: it "should give me the option to upload a photo or pick from
  // the album", not open with the photos loaded
  it('opens on the two choices, loading none of the map’s photos', () => {
    open();
    expect(document.querySelector('[data-portrait-choose]')).toBeTruthy();
    expect(screen.getByLabelText('Upload a photo of Charlie')).toBeTruthy();
    expect(button('Pick from the album')).toBeTruthy();
    expect(usePhotoPage).not.toHaveBeenCalled();
    expect(document.querySelector('[data-portrait-album]')).toBeNull();
    expect(document.querySelector('[data-portrait-choice]')).toBeNull();
  });

  it('shows the album once it’s picked, and goes back to the choices', () => {
    openAlbum();
    expect(document.querySelector('[data-portrait-choose]')).toBeNull();
    expect(document.activeElement.textContent).toBe('Choose one of the map’s photos');
    fireEvent.click(button('Back'));
    expect(document.querySelector('[data-portrait-choose]')).toBeTruthy();
    expect(document.querySelector('[data-portrait-album]')).toBeNull();
  });

  it('goes back to the album from a photo picked there, without loading it again', () => {
    // Counts the album's mounts: each would load its first page again
    const mounts = vi.fn();
    usePhotoPage.mockImplementation(() => {
      React.useEffect(() => mounts(), []);
      return { photos: PHOTOS, loading: false, error: null, nextCursor: null, loadMore: more };
    });
    openAlbum();
    fireEvent.click(screen.getByText('First morning in Rome').closest('button'));
    expect(document.querySelector('[data-portrait-album]').parentElement.hidden).toBe(true);
    fireEvent.click(button('Choose another photo'));
    expect(document.querySelector('[data-portrait-album]').parentElement.hidden).toBe(false);
    expect(document.querySelector('[data-portrait-choice="p-rome"]')).toBeTruthy();
    expect(mounts).toHaveBeenCalledTimes(1);
    expect(document.querySelector('[data-portrait-cropper]')).toBeNull();
  });

  it('offers the map’s photos, never a video or a hidden one', () => {
    openAlbum();
    expect(document.querySelector('[role="dialog"]').textContent).toContain('Charlie’s passport photo');
    expect(usePhotoPage).toHaveBeenCalledWith({ mapId: 'map-1', display: true, limit: 60 });
    expect([...document.querySelectorAll('[data-portrait-choice]')].map((b) => b.getAttribute('data-portrait-choice'))).toEqual(['p-rome']);
    fireEvent.click(screen.getByText('Show more photos'));
    expect(more).toHaveBeenCalled();
  });

  // 21 Dec 2026, the user's wish: "The border for all photos is white"
  it('frames each of the map’s photos in white, never cream or red', () => {
    openAlbum();
    const tile = document.querySelector('[data-portrait-choice="p-rome"]').className;
    expect(tile.split(' ')).toEqual(expect.arrayContaining(['border-4', 'border-photo-white', 'bg-photo-white']));
    expect(tile).not.toMatch(/poster-cream|border-poster-red/);
  });

  it('places the chosen photo in the box by drag, the arrow keys and zoom, then saves it', async () => {
    const { onSaved, onClose } = openAlbum();
    fireEvent.click(screen.getByText('First morning in Rome').closest('button'));
    const cropper = document.querySelector('[data-portrait-cropper]');
    expect(cropper.querySelector('img').getAttribute('src')).toBe('/rome-d.jpg');
    fireEvent.change(screen.getByLabelText('Zoom'), { target: { value: '2' } });
    fireEvent.keyDown(cropper, { key: 'ArrowLeft' });
    fireEvent.keyDown(cropper, { key: 'ArrowUp' });
    expect(cropper.querySelector('img').style.transform).toBe('scale(2)');
    fireEvent.click(button('Save the photo'));
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith(SAVED));
    expect(updateTravellerPassport).toHaveBeenCalledWith('map-1', 'trav-test', { photo: { photoId: 'p-rome', focusX: 0.51, focusY: 0.51, zoom: 2 } });
    expect(onClose).toHaveBeenCalled();
  });

  it('moves the photo with a drag, as it follows the pointer', () => {
    openAlbum();
    fireEvent.click(screen.getByText('First morning in Rome').closest('button'));
    const cropper = document.querySelector('[data-portrait-cropper]');
    Object.defineProperty(cropper, 'clientWidth', { value: 100 });
    Object.defineProperty(cropper, 'clientHeight', { value: 100 });
    fireEvent.pointerDown(cropper, { clientX: 50, clientY: 50, pointerId: 1 });
    fireEvent.pointerMove(cropper, { clientX: 70, clientY: 50, pointerId: 1 });
    fireEvent.pointerUp(cropper, { pointerId: 1 });
    expect(cropper.querySelector('img').style.objectPosition).toBe('30% 50%');
  });

  it('opens on the choice, with the photo it has, which can be taken off', async () => {
    const { onSaved } = open(SAVED);
    expect(document.querySelector('[data-portrait-cropper]')).toBeNull();
    expect(document.querySelector('[data-portrait-current="MAP"] img').getAttribute('src')).toBe('/rome-d.jpg');
    fireEvent.click(button('Take the photo off'));
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(updateTravellerPassport).toHaveBeenCalledWith('map-1', 'trav-test', { photo: null });
  });

  it('moves or zooms the photo it has, keeping it (`current`)', async () => {
    const uploaded = { ...CHARLIE, photo: { source: 'UPLOAD', photoId: null, url: 'blob:old', focusX: 0.3, focusY: 0.6, zoom: 2 } };
    const { onSaved } = open(uploaded);
    fireEvent.click(button('Move or zoom this photo'));
    const cropper = document.querySelector('[data-portrait-cropper]');
    // It starts where it was
    expect(cropper.querySelector('img').getAttribute('src')).toBe('blob:old');
    expect(cropper.querySelector('img').style.objectPosition).toBe('30% 60%');
    fireEvent.change(screen.getByLabelText('Zoom'), { target: { value: '3' } });
    fireEvent.click(button('Save the photo'));
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(updateTravellerPassport).toHaveBeenCalledWith('map-1', 'trav-test', { photo: { current: true, focusX: 0.3, focusY: 0.6, zoom: 3 } });
    expect(uploadPortrait).not.toHaveBeenCalled();
  });

  it('says why it couldn’t be saved, and stays open', async () => {
    updateTravellerPassport.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Verify your email first.' }));
    const { onClose } = open(SAVED);
    fireEvent.click(button('Move or zoom this photo'));
    fireEvent.click(button('Save the photo'));
    expect(await screen.findByText('Verify your email first.')).toBeTruthy();
    expect(onClose).not.toHaveBeenCalled();
  });

  // 11 Dec 2026, the user's wish: "i should also be allowed to upload one"
  describe('a photo uploaded from the device', () => {
    const pick = (file = new File(['x'], 'me.jpg', { type: 'image/jpeg' })) =>
      fireEvent.change(document.querySelector('[data-portrait-file]'), { target: { files: [file] } });

    it('is offered first, for the passport alone, and placed in the box before anything is sent', async () => {
      const { onSaved, onClose } = open();
      expect(screen.getByLabelText('Upload a photo of Charlie')).toBeTruthy();
      expect(document.querySelector('[data-portrait-file]').getAttribute('accept')).toBe('image/jpeg,image/png,image/webp');
      expect(screen.getByText('An uploaded photo is kept for the passport alone, never added to the map’s photos.')).toBeTruthy();
      pick();
      const cropper = await waitFor(() => {
        const found = document.querySelector('[data-portrait-cropper]');
        expect(found).toBeTruthy();
        return found;
      });
      expect(cropper.querySelector('img').getAttribute('src')).toBe('blob:picked');
      // Nothing is sent until it's saved
      expect(uploadPortrait).not.toHaveBeenCalled();
      fireEvent.change(screen.getByLabelText('Zoom'), { target: { value: '1.5' } });
      fireEvent.click(button('Save the photo'));
      await waitFor(() => expect(onSaved).toHaveBeenCalledWith(SAVED));
      expect(uploadPortrait).toHaveBeenCalledWith('map-1', 'trav-test', expect.objectContaining({ kind: 'file', contentType: 'image/webp' }), { pet: false });
      expect(updateTravellerPassport).toHaveBeenCalledWith('map-1', 'trav-test', {
        photo: { key: 'myplanetview/portraits/map-1/face-abc.webp', focusX: 0.5, focusY: 0.5, zoom: 1.5 },
      });
      expect(onClose).toHaveBeenCalled();
    });

    it('says why a file can’t be used, and stays on the choice', async () => {
      preparePortrait.mockRejectedValue(new Error('That photo is in Apple’s HEIC format, which browsers can’t read. Please save it as a JPEG first.'));
      open();
      pick(new File(['x'], 'me.heic', { type: 'image/heic' }));
      expect(await screen.findByText(/HEIC format/)).toBeTruthy();
      expect(document.querySelector('[data-portrait-cropper]')).toBeNull();
      expect(document.querySelector('[data-portrait-choose]')).toBeTruthy();
    });

    it('says when the upload fails, sending no save', async () => {
      uploadPortrait.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'That photo is too big. Please choose a smaller one.' }));
      const { onClose } = open();
      pick();
      await waitFor(() => expect(document.querySelector('[data-portrait-cropper]')).toBeTruthy());
      fireEvent.click(button('Save the photo'));
      expect(await screen.findByText('That photo is too big. Please choose a smaller one.')).toBeTruthy();
      expect(updateTravellerPassport).not.toHaveBeenCalled();
      expect(onClose).not.toHaveBeenCalled();
    });

    it('lets another photo be chosen instead, letting go of the one read', async () => {
      open();
      pick();
      await waitFor(() => expect(document.querySelector('[data-portrait-cropper]')).toBeTruthy());
      fireEvent.click(button('Choose another photo'));
      expect(document.querySelector('[data-portrait-choose]')).toBeTruthy();
      await waitFor(() => expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:picked'));
    });
  });

  // 1 Jan 2027, the user's wish: "Add a pet to the passport", its photo as a traveller's
  describe('a pet’s photo (`forPet`)', () => {
    const REX = { id: 'pet-rex', name: 'Rex', animal: 'DOG', photo: null };
    const SAVED_REX = { ...REX, photo: { source: 'MAP', photoId: 'p-rome', url: '/rome-d.jpg', focusX: 0.5, focusY: 0.5, zoom: 1 } };
    const openPet = () => {
      const handlers = { onSaved: vi.fn(), onClose: vi.fn() };
      render(<TravellerPhotoDialog forPet mapId='map-1' traveller={REX} {...handlers} />);
      return handlers;
    };
    beforeEach(() => updatePet.mockResolvedValue({ pet: SAVED_REX }));

    it('saves one of the map’s photos through the pet’s own route, handing back the pet', async () => {
      const { onSaved, onClose } = openPet();
      expect(document.querySelector('[role="dialog"]').textContent).toContain('Rex’s passport photo');
      fireEvent.click(button('Pick from the album'));
      fireEvent.click(screen.getByText('First morning in Rome').closest('button'));
      fireEvent.click(button('Save the photo'));
      await waitFor(() => expect(onSaved).toHaveBeenCalledWith(SAVED_REX));
      expect(updatePet).toHaveBeenCalledWith('map-1', 'pet-rex', { photo: { photoId: 'p-rome', focusX: 0.5, focusY: 0.5, zoom: 1 } });
      expect(updateTravellerPassport).not.toHaveBeenCalled();
      expect(onClose).toHaveBeenCalled();
    });

    it('uploads one for the pet alone, then saves it on the pet', async () => {
      const { onSaved } = openPet();
      fireEvent.change(document.querySelector('[data-portrait-file]'), { target: { files: [new File(['x'], 'rex.jpg', { type: 'image/jpeg' })] } });
      await waitFor(() => expect(document.querySelector('[data-portrait-cropper]')).toBeTruthy());
      fireEvent.click(button('Save the photo'));
      await waitFor(() => expect(onSaved).toHaveBeenCalledWith(SAVED_REX));
      expect(uploadPortrait).toHaveBeenCalledWith('map-1', 'pet-rex', expect.objectContaining({ kind: 'file' }), { pet: true });
      expect(updatePet).toHaveBeenCalledWith('map-1', 'pet-rex', { photo: { key: 'myplanetview/portraits/map-1/face-abc.webp', focusX: 0.5, focusY: 0.5, zoom: 1 } });
      expect(updateTravellerPassport).not.toHaveBeenCalled();
    });
  });
});

describe('TravellerSignatureDialog', () => {
  const open = (traveller = CHARLIE) => {
    const handlers = { onSaved: vi.fn(), onClose: vi.fn() };
    render(<TravellerSignatureDialog mapId='map-1' traveller={traveller} {...handlers} />);
    const pad = document.querySelector('[data-signature-pad]');
    pad.getBoundingClientRect = () => ({ left: 0, top: 0, width: 300, height: 100, right: 300, bottom: 100 });
    return { ...handlers, pad };
  };

  it('draws strokes with the pointer and saves them as a path', async () => {
    const { pad, onSaved } = open();
    expect(button('Save the signature').disabled).toBe(true);
    fireEvent.pointerDown(pad, { clientX: 10, clientY: 50, pointerId: 1 });
    fireEvent.pointerMove(pad, { clientX: 40, clientY: 30, pointerId: 1 });
    fireEvent.pointerMove(pad, { clientX: 70, clientY: 60, pointerId: 1 });
    fireEvent.pointerUp(pad, { pointerId: 1 });
    // Moving without the button down draws nothing
    fireEvent.pointerMove(pad, { clientX: 200, clientY: 10, pointerId: 1 });
    expect(pad.querySelector('path').getAttribute('d')).toBe('M10 50L40 30L70 60');
    fireEvent.click(button('Save the signature'));
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(updateTravellerPassport).toHaveBeenCalledWith('map-1', 'trav-test', { signature: 'M10 50L40 30L70 60' });
  });

  it('starts again, and goes back to the name in handwriting', async () => {
    const { pad, onSaved } = open({ ...CHARLIE, signature: 'M1 1L50 50' });
    fireEvent.pointerDown(pad, { clientX: 10, clientY: 50, pointerId: 1 });
    fireEvent.pointerUp(pad, { pointerId: 1 });
    expect(pad.querySelector('path')).toBeTruthy();
    fireEvent.click(button('Start again'));
    expect(pad.querySelector('path')).toBeNull();
    // The signature there now, for comparison
    expect(screen.getByRole('img', { name: 'Charlie’s signature' })).toBeTruthy();
    fireEvent.click(button('Use the name instead'));
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(updateTravellerPassport).toHaveBeenCalledWith('map-1', 'trav-test', { signature: null });
  });

  it('has nothing to take off without a signature', () => {
    open();
    expect(button('Use the name instead').disabled).toBe(true);
  });
});
