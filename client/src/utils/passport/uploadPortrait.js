// A passport photo uploaded for a traveller alone (11 Dec 2026, the user's wish: "i should also be
// allowed to upload one"; docs/API.md "Passport"). The chosen file is drawn again at most
// PORTRAIT_EDGE on its long side, as WebP (JPEG where the browser can't write WebP), which also
// leaves its location and camera details behind; it's sent only once it's placed and saved, so
// a photo looked at and put back is never uploaded. Never one of the map's photos: it's not in
// the album, a gallery or a slideshow.
import { presignPetPhoto, presignTravellerPortrait } from '@/api/travelApi';
import { decode, encode } from '@/utils/photos/makePhotoCopies';
import { putFile } from '@/utils/photos/putFile';
import { PORTRAIT_PICTURE_MAX_BYTES } from './travellerDetails';

// The passport's photo box is at most 10rem wide; zoomed four times on a sharp screen, 1,600
// pixels still fill it
export const PORTRAIT_EDGE = 1600;
const PORTRAIT_QUALITY = 0.85;

export const NOT_A_PICTURE = 'Please choose a photo: a JPEG, PNG or WebP picture.';
const HEIC_FILE = 'That photo is in Apple’s HEIC format, which browsers can’t read. Please save it as a JPEG first.';
const TOO_DETAILED = 'That photo is too detailed to use. Please choose another.';

const isHeic = (file) => /heic|heif/i.test(file?.type ?? '') || /\.(heic|heif)$/i.test(file?.name ?? '');
const looksLikePicture = (file) => file?.type?.startsWith('image/') || /\.(jpe?g|png|webp|gif|avif)$/i.test(file?.name ?? '');

/**
 * A file checked and drawn again for the passport. -> `{ blob, contentType, url }` (`url` an
 * object URL for the cropper; the caller revokes it). Throws an Error with words to show.
 */
export async function preparePortrait(file) {
  if (isHeic(file)) throw new Error(HEIC_FILE);
  if (!looksLikePicture(file)) throw new Error(NOT_A_PICTURE);
  let bitmap;
  try {
    bitmap = await decode(file);
  } catch {
    throw new Error(NOT_A_PICTURE);
  }
  let picture;
  try {
    picture = await encode(bitmap, PORTRAIT_EDGE, PORTRAIT_QUALITY);
  } finally {
    bitmap.close?.();
  }
  if (picture.blob.size > PORTRAIT_PICTURE_MAX_BYTES) throw new Error(TOO_DETAILED);
  return { blob: picture.blob, contentType: picture.contentType, url: URL.createObjectURL(picture.blob) };
}

/**
 * Send a prepared picture straight to the bucket, a traveller's, or with `pet` a pet's (1 Jan
 * 2027: `id` is the pet's). -> its key, for the passport's save
 */
export async function uploadPortrait(mapId, id, { blob, contentType }, { pet = false } = {}) {
  const bytes = blob.size;
  const presign = pet ? presignPetPhoto : presignTravellerPortrait;
  const { key, upload } = await presign(mapId, id, { contentType, bytes });
  await putFile(upload.url, blob, contentType, undefined, bytes);
  return key;
}
