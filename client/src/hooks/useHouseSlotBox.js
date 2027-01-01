import { useLayoutEffect, useState } from 'react';
// Utils
import { houseSlotBox } from '@/utils/plans/houseSlotBox';

const pinned = (el, scroller) => {
  for (let at = el; at && at !== scroller; at = at.parentElement) if (/(fixed|sticky)/.test(getComputedStyle(at).position)) return true;
  return false;
};

/**
 * How much of the gallery `list` the screen shows: its scrolling part (or the window) as far as it's
 * on screen, less anything pinned over its top or foot (a panel's heading, a bar of buttons).
 */
function shownHeight(list) {
  let scroller = list.parentElement;
  while (scroller && !/(auto|scroll)/.test(getComputedStyle(scroller).overflowY)) scroller = scroller.parentElement;
  const rect = scroller ? scroller.getBoundingClientRect() : { top: 0, bottom: window.innerHeight };
  let top = Math.max(rect.top, 0);
  let bottom = Math.min(rect.bottom, window.innerHeight);
  if (document.elementsFromPoint) {
    const over = (y) => document.elementsFromPoint(window.innerWidth / 2, y).filter((el) => pinned(el, scroller)).map((el) => el.getBoundingClientRect());
    for (const r of over(top + 2)) if (r.height < window.innerHeight / 2) top = Math.max(top, r.bottom);
    for (const r of over(bottom - 2)) if (r.height < window.innerHeight / 2) bottom = Math.min(bottom, r.top);
  }
  return bottom - top;
}

/** The gallery grid `list`'s measures for houseSlotBox: its columns, a row's pitch, its gap; the box, with the columns. */
function measure(list, kind) {
  const style = getComputedStyle(list);
  const cols = style.gridTemplateColumns.split(' ').filter(Boolean).length;
  const gap = parseFloat(style.rowGap) || 0;
  const tile = list.querySelector(':scope > li:not([data-offer-slot])');
  const pitch = tile ? tile.getBoundingClientRect().height + gap : 0;
  const viewport = { width: window.innerWidth, height: window.innerHeight };
  const box = houseSlotBox({ kind, cols, pitch, gap, listWidth: list.clientWidth, viewport, visibleHeight: shownHeight(list) });
  return box && { ...box, cols };
}

const same = (a, b) => a === b || (a && b && a.span === b.span && a.full === b.full && a.rows === b.rows && a.height === b.height && a.cols === b.cols);

/**
 * The box our own advert takes in the gallery grid `list` (an element; utils/plans/houseSlotBox.js),
 * for a gallery `kind` ('country', 'trip', 'album'): `{ span, full, rows, height, cols }` (`cols` the grid's), null where it shows
 * none, undefined until measured. Measured again as the grid or the screen changes size, and when
 * its first photo comes (`ready`).
 */
export default function useHouseSlotBox(list, kind, ready) {
  const [box, setBox] = useState(undefined);
  useLayoutEffect(() => {
    if (!list || !kind || !ready) return undefined;
    const read = () => {
      const next = measure(list, kind);
      setBox((prev) => (same(prev, next) ? prev : next));
    };
    read();
    window.addEventListener('resize', read);
    const observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(read);
    observer?.observe(list);
    return () => {
      window.removeEventListener('resize', read);
      observer?.disconnect();
    };
  }, [list, kind, ready]);
  return kind ? box : undefined;
}
