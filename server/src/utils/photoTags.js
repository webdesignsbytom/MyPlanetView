// A photo's tags (docs/API.md "Photos"; 15 Dec 2026, the user's wish: in the photo viewer,
// "display any image tags and allow people to add new tags"). Pure, so they're unit-tested;
// the client's copy is client/src/utils/photos/photoTags.js (compared by a test).

// At most 20 a photo (CHECK photo_tags), each one line of up to 30
export const PHOTO_TAGS_MAX = 20;
export const PHOTO_TAG_MAX = 30;

// HTML tags go, and so do control characters (line breaks too), the line and paragraph
// separators and the bidi controls, as in a person's name (utils/moments.js cleanPersonName)
const MARKUP = /<[^>]*>/g;
const NOT_IN_A_TAG = /[\p{Cc}\u{2028}\u{2029}\u{202A}-\u{202E}\u{2066}-\u{2069}]/gu;

/**
 * One tag as typed, cleaned: one line, single spaces, trimmed, a leading # or two dropped
 * ("#sunset" is "sunset"), at most PHOTO_TAG_MAX characters; '' when nothing's left.
 */
export function cleanPhotoTag(value) {
  if (typeof value !== 'string') return '';
  const oneLine = value
    .replace(MARKUP, '')
    .replace(NOT_IN_A_TAG, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .replace(/^#+\s*/, '');
  // By code point, so a character outside the BMP (an emoji) is never cut in half
  return Array.from(oneLine).slice(0, PHOTO_TAG_MAX).join('').trim();
}

/**
 * A photo's tags from a request body: a list of words, null or [] for none. Each is cleaned
 * (cleanPhotoTag), and empty ones and repeats (whatever their capitals) dropped, the first
 * kept. More than PHOTO_TAGS_MAX, or anything but a list of text, is refused.
 * -> `{ ok: true, value: undefined }` when missing (leave as is); `{ ok: true, value: [tags] }`;
 *    `{ ok: false }` otherwise.
 */
export function parsePhotoTags(input) {
  if (input === undefined) return { ok: true, value: undefined };
  if (input === null) return { ok: true, value: [] };
  if (!Array.isArray(input) || input.length > PHOTO_TAGS_MAX || !input.every((tag) => typeof tag === 'string')) return { ok: false };
  const tags = [];
  const seen = new Set();
  for (const tag of input.map(cleanPhotoTag)) {
    const key = tag.toLowerCase();
    if (!tag || seen.has(key)) continue;
    seen.add(key);
    tags.push(tag);
  }
  return { ok: true, value: tags };
}
