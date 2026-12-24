// Handing a picture on (the share card): the phone's or computer's own share sheet where it
// takes files (Instagram, WhatsApp, Messages…), else a download.
import { trackShare } from '@/utils/analytics/siteActions';
import { FULL_BUSINESS_URL, SHORT_BUSINESS_URL } from '@/utils/constants/constants';

/**
 * The words sent with a picture, the site's address on a line under them (23 Dec 2026, the user's
 * wish: "include a url for the website. Just the sites url not theirs"), so the caption has a link
 * to tap. In the words, not the share's `url`: Android drops that when files go with it. Added as
 * it's sent, never into the words box; not twice when the words already have it.
 */
export function withSiteAddress(text) {
  const words = (text || '').trim();
  if (words.toLowerCase().includes(SHORT_BUSINESS_URL)) return words;
  return words ? `${words}\n${FULL_BUSINESS_URL}` : FULL_BUSINESS_URL;
}

/** Can this browser share an image file? */
export function canShareImages() {
  if (typeof navigator === 'undefined' || typeof navigator.canShare !== 'function' || typeof File === 'undefined') return false;
  try {
    return navigator.canShare({ files: [new File([''], 'card.png', { type: 'image/png' })] });
  } catch {
    return false;
  }
}

/** Can this browser share this file as it is (a travel video, 10 Dec 2026, job 8)? */
export function canShareFile(blob, fileName) {
  if (!blob || typeof navigator === 'undefined' || typeof navigator.canShare !== 'function' || typeof File === 'undefined') return false;
  try {
    return navigator.canShare({ files: [new File([blob], fileName, { type: blob.type })] });
  } catch {
    return false;
  }
}

/**
 * Open the share sheet with the picture (or a video: `method` 'video'). -> false when the person
 * closed it without sharing.
 */
export async function shareImage(blob, { fileName, title, text, contentType = 'card', method = 'picture' }) {
  const file = new File([blob], fileName, { type: blob.type || 'image/png' });
  try {
    await navigator.share({ files: [file], title, text: withSiteAddress(text) });
    trackShare({ method, contentType });
    return true;
  } catch (err) {
    if (err?.name === 'AbortError') return false;
    throw err;
  }
}

const filesOf = (pictures) => pictures.map(({ blob, fileName }) => new File([blob], fileName, { type: blob.type || 'image/png' }));

/** Can this browser share these pictures (`[{ blob, fileName }]`) together? */
export function canShareImageSet(pictures) {
  if (!pictures?.length || typeof navigator === 'undefined' || typeof navigator.canShare !== 'function' || typeof File === 'undefined') return false;
  try {
    return navigator.canShare({ files: filesOf(pictures) });
  } catch {
    return false;
  }
}

/**
 * Open the share sheet with several pictures at once (a year's stories, 10 Dec 2026), in
 * order. -> false when the person closed it without sharing.
 */
export async function shareImageSet(pictures, { title, text, contentType = 'story' }) {
  try {
    await navigator.share({ files: filesOf(pictures), title, text: withSiteAddress(text) });
    trackShare({ method: 'picture', contentType });
    return true;
  } catch (err) {
    if (err?.name === 'AbortError') return false;
    throw err;
  }
}

/** Save the picture as a file. */
export function downloadImage(blob, fileName) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = fileName;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 2000);
}

/**
 * Save several pictures, one after another (a browser may ask once whether the site can save
 * several files).
 */
export async function downloadImages(pictures, { gapMs = 300 } = {}) {
  for (const [i, picture] of pictures.entries()) {
    if (i) await new Promise((resolve) => window.setTimeout(resolve, gapMs));
    downloadImage(picture.blob, picture.fileName);
  }
}
