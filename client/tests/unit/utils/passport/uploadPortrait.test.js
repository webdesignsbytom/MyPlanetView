// A passport photo uploaded for a traveller alone (utils/passport/uploadPortrait.js; 11 Dec 2026,
// the user's wish: "i should also be allowed to upload one"): drawn again in the browser, then
// presigned and sent straight to the bucket.
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { PORTRAIT_EDGE, preparePortrait, uploadPortrait } from '@/utils/passport/uploadPortrait';
import { decode, encode } from '@/utils/photos/makePhotoCopies';
import { putFile } from '@/utils/photos/putFile';
import { presignPetPhoto, presignTravellerPortrait } from '@/api/travelApi';

vi.mock('@/utils/photos/makePhotoCopies', () => ({ decode: vi.fn(), encode: vi.fn() }));
vi.mock('@/utils/photos/putFile', () => ({ putFile: vi.fn() }));
vi.mock('@/api/travelApi', () => ({ presignPetPhoto: vi.fn(), presignTravellerPortrait: vi.fn() }));

const bitmap = { width: 4000, height: 3000, close: vi.fn() };
const drawn = new Blob(['webp'], { type: 'image/webp' });

beforeEach(() => {
  vi.clearAllMocks();
  decode.mockResolvedValue(bitmap);
  encode.mockResolvedValue({ blob: drawn, width: PORTRAIT_EDGE, height: 1200, contentType: 'image/webp' });
  URL.createObjectURL = vi.fn(() => 'blob:drawn');
});

describe('preparePortrait', () => {
  it('draws the photo again at most 1,600 pixels on its long side, for the cropper', async () => {
    const picture = await preparePortrait(new File(['x'], 'me.jpg', { type: 'image/jpeg' }));
    expect(PORTRAIT_EDGE).toBe(1600);
    expect(encode).toHaveBeenCalledWith(bitmap, 1600, 0.85);
    expect(bitmap.close).toHaveBeenCalled();
    expect(picture).toEqual({ blob: drawn, contentType: 'image/webp', url: 'blob:drawn' });
  });

  it('says how to send an iPhone’s HEIC photo, and refuses what isn’t a picture', async () => {
    await expect(preparePortrait(new File(['x'], 'IMG_1.HEIC', { type: '' }))).rejects.toThrow(/save it as a JPEG/);
    await expect(preparePortrait(new File(['x'], 'notes.pdf', { type: 'application/pdf' }))).rejects.toThrow('Please choose a photo: a JPEG, PNG or WebP picture.');
    expect(decode).not.toHaveBeenCalled();
  });

  it('says so when the browser can’t read it, or it’s still too big', async () => {
    decode.mockRejectedValueOnce(new Error('no'));
    await expect(preparePortrait(new File(['x'], 'me.png', { type: 'image/png' }))).rejects.toThrow('Please choose a photo: a JPEG, PNG or WebP picture.');
    encode.mockResolvedValueOnce({ blob: { size: 6 * 1024 * 1024 }, contentType: 'image/jpeg' });
    await expect(preparePortrait(new File(['x'], 'me.png', { type: 'image/png' }))).rejects.toThrow(/too detailed/);
  });
});

describe('uploadPortrait', () => {
  it('presigns its exact size and type, sends it there, and gives back its key', async () => {
    presignTravellerPortrait.mockResolvedValue({ key: 'myplanetview/portraits/m/face-a.webp', upload: { url: 'https://bucket/put' } });
    const key = await uploadPortrait('m', 't', { blob: drawn, contentType: 'image/webp' });
    expect(presignTravellerPortrait).toHaveBeenCalledWith('m', 't', { contentType: 'image/webp', bytes: drawn.size });
    expect(putFile).toHaveBeenCalledWith('https://bucket/put', drawn, 'image/webp', undefined, drawn.size);
    expect(key).toBe('myplanetview/portraits/m/face-a.webp');
  });

  it('sends nothing when the presign is refused', async () => {
    presignTravellerPortrait.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Verify your email first.' }));
    await expect(uploadPortrait('m', 't', { blob: drawn, contentType: 'image/webp' })).rejects.toMatchObject({ friendlyMessage: 'Verify your email first.' });
    expect(putFile).not.toHaveBeenCalled();
  });

  // 1 Jan 2027: pets on the passport
  it('presigns a pet’s through the pet’s own route', async () => {
    presignPetPhoto.mockResolvedValue({ key: 'myplanetview/portraits/m/face-b.webp', upload: { url: 'https://bucket/pet' } });
    const key = await uploadPortrait('m', 'pet-1', { blob: drawn, contentType: 'image/webp' }, { pet: true });
    expect(presignPetPhoto).toHaveBeenCalledWith('m', 'pet-1', { contentType: 'image/webp', bytes: drawn.size });
    expect(presignTravellerPortrait).not.toHaveBeenCalled();
    expect(putFile).toHaveBeenCalledWith('https://bucket/pet', drawn, 'image/webp', undefined, drawn.size);
    expect(key).toBe('myplanetview/portraits/m/face-b.webp');
  });
});
