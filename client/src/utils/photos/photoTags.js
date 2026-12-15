// A photo's tags (docs/API.md "Photos"; 15 Dec 2026, the user's wish: in the photo viewer,
// "display any image tags and allow people to add new tags"). The server's rules copied
// (server/src/utils/photoTags.js; a test compares them), for the viewer and the mock.

// At most 20 a photo, each one line of up to 30
export const PHOTO_TAGS_MAX = 20;
export const PHOTO_TAG_MAX = 30;

// HTML tags go, and so do control characters (line breaks too), the line and paragraph
// separators and the bidi controls
const MARKUP = /<[^>]*>/g;
const NOT_IN_A_TAG = /[\p{Cc}\u{2028}\u{2029}\u{202A}-\u{202E}\u{2066}-\u{2069}]/gu;

/** One tag as typed, cleaned: one line, single spaces, trimmed, a leading # dropped, at most PHOTO_TAG_MAX characters; '' when nothing's left. */
export function cleanPhotoTag(value) {
  if (typeof value !== 'string') return '';
  const oneLine = value
    .replace(MARKUP, '')
    .replace(NOT_IN_A_TAG, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .replace(/^#+\s*/, '');
  return Array.from(oneLine).slice(0, PHOTO_TAG_MAX).join('').trim();
}

/**
 * A photo's tags, from a request body (the mock): a list of words, null or [] for none, each
 * cleaned, empty ones and repeats (whatever their capitals) dropped. More than
 * PHOTO_TAGS_MAX, or anything but a list of text, is refused.
 * -> `{ ok: true, value: undefined }` when missing; `{ ok: true, value: [tags] }`; `{ ok: false }`.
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

/** `tags` with `typed` added at the end, cleaned; the same list when it's empty, there already (whatever its capitals) or the list is full. */
export function addPhotoTag(tags, typed) {
  const tag = cleanPhotoTag(typed);
  if (!tag || tags.length >= PHOTO_TAGS_MAX || tags.some((other) => other.toLowerCase() === tag.toLowerCase())) return tags;
  return [...tags, tag];
}
