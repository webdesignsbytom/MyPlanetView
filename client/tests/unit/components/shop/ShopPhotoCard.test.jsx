// The print shop's photo (src/components/shop/ShopPhotoCard.jsx; 19 Dec 2026, the user's wish:
// "choose photo is supposed to open your album or open your file explorer ... we want to offer
// both options"): the sample until a photo is chosen, then one from the map's albums or the device.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import ShopPhotoCard from '@/components/shop/ShopPhotoCard';
import { getPhoto } from '@/api/travelApi';
import useDefaultMap from '@/hooks/useDefaultMap';
import { photoAsBlob } from '@/utils/postcards/uploadPostcardPicture';
import { FULL_CROP } from '@/utils/shop/shopRules';
import { shopProductFor } from '@/utils/shop/shopProducts';
import { LOGIN_PAGE_URL } from '@/utils/constants/routes';
import { authValue, elsewhere, renderPage, signedIn } from '../../pages/renderPage';

vi.mock('@/api/travelApi', () => ({ getPhoto: vi.fn() }));
vi.mock('@/hooks/useDefaultMap', () => ({ default: vi.fn() }));
vi.mock('@/utils/postcards/uploadPostcardPicture', () => ({ photoAsBlob: vi.fn() }));
vi.mock('@/utils/shop/shopDrawing', async (importOriginal) => ({ ...(await importOriginal()), productPicture: vi.fn(() => new Promise(() => {})) }));
// The album, as a list of the map's photos to press
vi.mock('@/components/photos/album/AlbumPickerDialog', () => ({
  default: ({ title, source, max, photosOnly, onChange, onClose }) => (
    <div role='dialog' aria-label={title} data-picker-map={source.mapId} data-max={max} data-photos-only={String(photosOnly)}>
      <button type='button' onClick={() => onChange([{ id: 'photo-belem', thumbUrl: 'belem.jpg' }])}>
        Tower of Belém
      </button>
      <button type='button' onClick={onClose}>
        Done
      </button>
    </div>
  ),
}));

const POSTCARD = shopProductFor('postcard');
const choice = { variantId: POSTCARD.variants[0].id, frame: null, layout: null, orientation: 'portrait', crop: FULL_CROP };
const photoState = (overrides = {}) => ({ picture: null, busy: false, error: '', choose: vi.fn(), ...overrides });

const open = ({ auth = signedIn(), photo = photoState(), sample = null } = {}) => {
  renderPage(
    <ShopPhotoCard product={POSTCARD} variant={POSTCARD.variants[0]} printFile={null} choice={choice} onCrop={vi.fn()} photo={photo} sample={sample} previewLabel='A postcard' />,
    { path: '/shop/:productKey', at: '/shop/postcard', auth },
  );
  return photo;
};
const source = (which) => document.querySelector(`[data-shop-photo-source="${which}"]`);

beforeEach(() => {
  vi.clearAllMocks();
  useDefaultMap.mockReturnValue({ mapId: 'map-home', noMap: false, error: null });
  getPhoto.mockResolvedValue({ photo: { id: 'photo-belem', originalUrl: 'https://bucket.test/belem-original.jpg', displayUrl: 'https://bucket.test/belem-display.webp' } });
  photoAsBlob.mockResolvedValue(new Blob(['jpeg'], { type: 'image/jpeg' }));
});

describe('ShopPhotoCard', () => {
  it('offers both ways in, drawn alike: the map’s albums and the device', () => {
    open();
    const albums = source('albums');
    expect(albums.tagName).toBe('BUTTON');
    expect(albums.getAttribute('aria-haspopup')).toBe('dialog');
    expect(albums.textContent).toContain('Choose from your albums');
    expect(albums.textContent).toContain('Any photo on your map');
    // A box that opens a dialog, not a part under it: no arrow
    expect(albums.querySelectorAll('svg')).toHaveLength(1);
    const upload = source('upload');
    expect(upload.textContent).toContain('Upload from your device');
    const input = upload.querySelector('input[type="file"][data-shop-photo-input]');
    expect(input.getAttribute('accept')).toBe('image/jpeg,image/png,image/webp');
    expect(document.querySelector('[data-shop-photo]').getAttribute('data-shop-photo')).toBe('none');
  });

  it('opens the map’s album to choose one photo, then reads its best copy as the photo', async () => {
    const photo = open();
    fireEvent.click(source('albums'));
    const dialog = await screen.findByRole('dialog', { name: 'Choose a photo' });
    expect(dialog.getAttribute('data-picker-map')).toBe('map-home');
    expect(dialog.getAttribute('data-max')).toBe('1');
    expect(dialog.getAttribute('data-photos-only')).toBe('true');
    fireEvent.click(screen.getByRole('button', { name: 'Tower of Belém' }));
    await waitFor(() => expect(photo.choose).toHaveBeenCalledTimes(1));
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(getPhoto).toHaveBeenCalledWith('photo-belem');
    // Its original, not the display copy
    expect(photoAsBlob).toHaveBeenCalledWith('https://bucket.test/belem-original.jpg');
    const file = photo.choose.mock.calls[0][0];
    expect(file).toBeInstanceOf(File);
    expect(file.type).toBe('image/jpeg');
  });

  it('takes the display copy when there’s no original to have', async () => {
    getPhoto.mockResolvedValue({ photo: { id: 'photo-belem', originalUrl: null, displayUrl: 'https://bucket.test/belem-display.webp' } });
    const photo = open();
    fireEvent.click(source('albums'));
    fireEvent.click(await screen.findByRole('button', { name: 'Tower of Belém' }));
    await waitFor(() => expect(photo.choose).toHaveBeenCalledTimes(1));
    expect(photoAsBlob).toHaveBeenCalledWith('https://bucket.test/belem-display.webp');
  });

  it('says so when an album photo can’t be fetched', async () => {
    photoAsBlob.mockRejectedValue(new Error('That photo couldn’t be fetched. Please try again, or choose another.'));
    const photo = open();
    fireEvent.click(source('albums'));
    fireEvent.click(await screen.findByRole('button', { name: 'Tower of Belém' }));
    expect((await screen.findByRole('alert')).textContent).toContain('couldn’t be fetched');
    expect(photo.choose).not.toHaveBeenCalled();
  });

  it('sends a visitor to sign in for their albums, and back here', () => {
    open({ auth: authValue() });
    expect(source('albums').textContent).toContain('Sign in to use the photos on your map');
    fireEvent.click(source('albums'));
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(LOGIN_PAGE_URL);
    expect(elsewhere().getAttribute('data-from')).toBe('/shop/postcard');
  });

  it('turns the albums off for an account with no map', () => {
    useDefaultMap.mockReturnValue({ mapId: null, noMap: true, error: null });
    open();
    expect(source('albums').disabled).toBe(true);
    expect(source('albums').textContent).toContain('Your map has no photos yet');
  });

  it('reads a file from the device as the photo', () => {
    const photo = open();
    const file = new File(['jpeg'], 'harbour.jpg', { type: 'image/jpeg' });
    fireEvent.change(document.querySelector('[data-shop-photo-input]'), { target: { files: [file] } });
    expect(photo.choose).toHaveBeenCalledWith(file);
  });

  it('shows the product wearing the sample until a photo is chosen', () => {
    open({ sample: { width: 1683, height: 1000 } });
    expect(document.querySelector('[data-shop-photo]').textContent).toContain('Here it’s wearing our sample.');
  });
});
