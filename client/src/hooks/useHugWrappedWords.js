import { useLayoutEffect } from 'react';
import { widestLine, wordRects } from '@/utils/layout/wrappedWords';

/**
 * Gives an element whose words wrap the width of its longest line, so what's drawn beside it
 * (a lined kicker's right-hand gold line, LinedKicker) sits as close to the words as the line on
 * the other side (20 Dec 2026, the user's report: on a phone the FAQ's "Frequently asked
 * questions" wrapped, and its right line sat far off past the room the box kept). Words on one
 * line are left as they are.
 *
 * The width goes straight on the element after it's drawn, never through React, so the first
 * render is the pre-rendered page's (hydration). It's worked out again when the room round it
 * (the element's parent's parent: its own box and its parent shrink with it) changes width, and
 * when a font arrives. `key` is the words, to measure again when they change.
 */
export default function useHugWrappedWords(ref, key) {
  useLayoutEffect(() => {
    const words = ref.current;
    const room = words?.parentElement?.parentElement;
    if (!words || !room) return undefined;
    let roomWidth = null;
    const fit = (force) => {
      const width = room.clientWidth;
      if (!force && width === roomWidth) return;
      roomWidth = width;
      words.style.width = '';
      const { lines, width: widest } = widestLine(wordRects(words));
      if (lines > 1) words.style.width = `${Math.ceil(widest)}px`;
    };
    fit(true);
    const observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(() => fit(false));
    observer?.observe(room);
    const fonts = typeof document === 'undefined' ? null : document.fonts;
    const refit = () => fit(true);
    fonts?.addEventListener?.('loadingdone', refit);
    return () => {
      observer?.disconnect();
      fonts?.removeEventListener?.('loadingdone', refit);
      words.style.width = '';
    };
  }, [ref, key]);
}
