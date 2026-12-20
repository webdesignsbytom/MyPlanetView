// Measuring words that wrap: a box whose words wrap onto a second line stays as wide as its room,
// not as wide as its longest line, which CSS can't shrink it to. These find the longest line from
// the boxes the browser draws each word in, so a box can be given that width
// (hooks/useHugWrappedWords.js; 20 Dec 2026, the user's report: the FAQ's "Frequently asked
// questions" wrapped on a phone and its right gold line sat far from the words).

/**
 * The lines a run of words is drawn on, from each word's boxes ({ top, bottom, left, right }): a
 * box joins the line whose middle it's level with, else starts a new one. Each line is its
 * leftmost and rightmost edge, top to bottom. Empty boxes are left out.
 */
export function wordLines(rects) {
  const lines = [];
  for (const rect of rects) {
    if (!(rect.right > rect.left)) continue;
    const middle = (rect.top + rect.bottom) / 2;
    const line = lines.find((each) => middle > each.top && middle < each.bottom);
    if (line) {
      line.left = Math.min(line.left, rect.left);
      line.right = Math.max(line.right, rect.right);
    } else {
      lines.push({ top: rect.top, bottom: rect.bottom, left: rect.left, right: rect.right });
    }
  }
  return lines.sort((a, b) => a.top - b.top);
}

/** How many lines the words are on, and the widest's width in pixels (0 with none). */
export function widestLine(rects) {
  const lines = wordLines(rects);
  return { lines: lines.length, width: lines.reduce((widest, line) => Math.max(widest, line.right - line.left), 0) };
}

/**
 * The boxes of each word (each run of letters without a space) in an element's text, as the
 * browser draws them: a word's own box never takes in the space after it, which hangs past a
 * line's end when the words wrap. Empty where the browser can't measure a Range (jsdom).
 */
export function wordRects(element) {
  if (typeof document === 'undefined' || typeof document.createRange !== 'function') return [];
  const rects = [];
  const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  for (let text = walker.nextNode(); text; text = walker.nextNode()) {
    for (const word of text.data.matchAll(/\S+/g)) {
      const range = document.createRange();
      range.setStart(text, word.index);
      range.setEnd(text, word.index + word[0].length);
      if (typeof range.getClientRects !== 'function') return [];
      rects.push(...range.getClientRects());
    }
  }
  return rects;
}
