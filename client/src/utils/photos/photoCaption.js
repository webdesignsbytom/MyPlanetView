// A photo's caption as the site shows it: its first letter always a capital (19 Dec 2026, the user's
// wish: "always capitalise the first letter of the caption"), the rest as typed. Only how it's
// shown: the caption itself is kept as written, so the edit form gives back what was typed.
// '' for none.
export function captionText(caption) {
  const text = typeof caption === 'string' ? caption.trim() : '';
  if (!text) return '';
  // The first character whole (an emoji or a letter outside the BMP is two UTF-16 units)
  const [first] = text;
  return first.toUpperCase() + text.slice(first.length);
}

/** The caption of a photo (or null), as shown: '' for none. */
export const photoCaption = (photo) => captionText(photo?.caption);
