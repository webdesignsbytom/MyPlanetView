// The share picture's shape chosen (10 Dec 2026, job 7): a post (4:5) or a story (9:16), as
// ShareCardPreview offers them. The last one chosen is kept for the visit, so the next picture
// comes the same shape.

export const CARD_FORMAT_KEY = 'mpv:shareCardFormat';

export const FORMAT_CHOICES = Object.freeze([
  Object.freeze({ id: 'post', label: 'Post', hint: 'for a feed' }),
  Object.freeze({ id: 'story', label: 'Story', hint: 'tall, for Stories, Reels, TikTok and WhatsApp status' }),
]);

/** The shape chosen last this visit: 'story', else 'post'. */
export function keptCardFormat() {
  try {
    return window.sessionStorage.getItem(CARD_FORMAT_KEY) === 'story' ? 'story' : 'post';
  } catch {
    return 'post';
  }
}

/** Keep the shape for the visit. */
export function keepCardFormat(format) {
  try {
    window.sessionStorage.setItem(CARD_FORMAT_KEY, format === 'story' ? 'story' : 'post');
  } catch {
    // Storage off: it's chosen for this picture only
  }
}

/** A story's file name from the card's: "my-planet-view-map-story.png". */
export const storyCardFileName = (fileName) => `${String(fileName || 'my-planet-view.png').replace(/\.png$/i, '')}-story.png`;
