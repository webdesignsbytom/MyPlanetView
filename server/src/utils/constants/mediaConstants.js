// S3 key prefix per project (buckets can be shared)
import { MB } from '../sizes.js';

export const BucketNamespace = 'myplanetview';

// Max upload size per MediaKind (bytes)
export const MAX_UPLOAD_BYTES = {
  IMAGE: 5 * MB,
  VIDEO: 20 * MB,
  FILE: 10 * MB,
};

// Photos: each size of a photo is its own file in the private bucket. A map keeps
// ORIGINAL or PRINT by its owner's plan (utils/planLimits.js), never both.
export const PHOTO_MAX_BYTES = {
  THUMB: 1 * MB,
  DISPLAY: 5 * MB,
  ORIGINAL: 50 * MB,
  // Economy's best copy: ~2,400 px, location removed (made in the browser), ~1 MB
  PRINT: 5 * MB,
};

// Every size is a plain web image. No HEIC: iPhones send a JPEG when a photo is
// picked in a browser, and the client refuses HEIC files (docs/SITE-DESIGN.md)
const WEB_IMAGE_TYPES = ['image/jpeg', 'image/webp', 'image/png'];
export const PHOTO_CONTENT_TYPES = {
  THUMB: WEB_IMAGE_TYPES,
  DISPLAY: WEB_IMAGE_TYPES,
  ORIGINAL: WEB_IMAGE_TYPES,
  // JPEG only: many print shops don't take WebP
  PRINT: ['image/jpeg'],
};

export const PHOTO_EXTENSIONS = {
  'image/jpeg': 'jpg',
  'image/webp': 'webp',
  'image/png': 'png',
  'video/mp4': 'mp4',
  'video/quicktime': 'mov',
};

// A video's file (its ORIGINAL; docs/API.md "Videos"): MP4 or MOV, at most 500 MB. The
// browser overwrites its location metadata before upload; its THUMB and DISPLAY are
// poster frames, so they follow the photo rules above.
export const VIDEO_CONTENT_TYPES = ['video/mp4', 'video/quicktime'];
export const VIDEO_MAX_BYTES = 500 * MB;

// Signed photo URLs: signed at the start of the hour, valid for two, so a file
// keeps the same URL for at least an hour and the browser cache works
export const PHOTO_URL_TTL_SECONDS = 2 * 60 * 60;
// The answer to a signed photo URL tells the browser to keep the file for as long as
// the URL lives (26 Dec 2026, the user's wish), so a photo seen again within the hour
// isn't fetched (and counted by R2) again; `private`, so no shared cache keeps it. Safe
// as a photo's file is never rewritten at its key (a copy gets a key of its own)
export const PHOTO_CACHE_CONTROL = `private, max-age=${PHOTO_URL_TTL_SECONDS}`;

// Presigned upload URLs
export const PHOTO_UPLOAD_URL_TTL_SECONDS = 10 * 60;

// A photo must be saved (POST /maps/:mapId/photos) within this time of its presign.
// It's below ORPHAN_PHOTO_AGE_MINUTES, so the clean-up never deletes the files of a
// photo that could still be saved.
export const PHOTO_SAVE_WINDOW_MINUTES = 50;

// The daily clean-up deletes unused uploads older than this: photo files nothing uses
// after an hour, every other upload after a day
export const ORPHAN_PHOTO_AGE_MINUTES = 60;
export const ORPHAN_AGE_HOURS = 24;

// Uploads a user may have started and not confirmed, counted over the last day (photo files:
// over PHOTO_SAVE_WINDOW_MINUTES, as an older one can't be saved; 1 Jan 2027): a presign above
// this answers 429. The uploader sends two photos (six files) at a time.
export const UNCONFIRMED_UPLOAD_WINDOW_HOURS = 24;
export const UNCONFIRMED_UPLOAD_LIMIT = Object.freeze({
  photo: 60, // files (three per photo at most)
  generic: 20, // avatars and contact images
});
