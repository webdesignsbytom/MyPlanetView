// Zooming a photo in on the part of it that matters (26 Dec 2026, the user's wish on the home
// page's "Your map is free": its celebration "bigger so we have less empty black space"). Pure.

/** How much of the photo's box its focus fills, across or down, whichever comes first. */
export const FOCUS_FILL = 0.8;

/**
 * Where to draw a picture in a box so its focus (`{ x, y, width, height }`, fractions of the
 * picture) fills `fill` of the box, but never so small that the picture leaves part of the box
 * bare: at least as big as covering it. The focus sits in the box's middle as far as the
 * picture's edges allow. `box` is `{ width, height }` in px, `aspect` the picture's width over
 * its height. Returns the picture's `{ width, height, left, top }` in px, left and top from
 * the box's corner (0 or less); null for a box with no size.
 */
export function focusFrame(box, aspect, focus, fill = FOCUS_FILL) {
  if (!(box?.width > 0 && box?.height > 0)) return null;
  const cover = Math.max(box.width, box.height * aspect);
  const fits = Math.min((fill * box.width) / focus.width, (fill * box.height * aspect) / focus.height);
  const width = Math.max(cover, fits);
  const height = width / aspect;
  const place = (boxSize, size, start, span) => Math.min(0, Math.max(boxSize - size, boxSize / 2 - (start + span / 2) * size));
  return {
    width,
    height,
    left: place(box.width, width, focus.x, focus.width),
    top: place(box.height, height, focus.y, focus.height),
  };
}
