/**
 * Keeps the boxes round a dropdown where they are while its list is open (2 Jan 2027, the browser
 * test run's finding 9: opening the country ticket's "Been there?" scrolled the ticket, cutting its
 * title off at the top; Antarctica's list, opening upwards, didn't). The open list is drawn over the
 * page, yet the browser scrolls the option it focuses "into view" through the dropdown's own boxes,
 * as if the list sat inside them: the stub, and the ticket's frame, which only clips (no one can
 * scroll it) but which a browser still can. So each box round the dropdown that scrolls is put back
 * at once, before the page is drawn again.
 *
 * `holdScrollWhileOpen(select)` holds from now until a choice is made, focus leaves the dropdown
 * and its list, or the person scrolls (the wheel or a finger) or presses somewhere else. A second
 * call while it holds keeps the first places. Returns the release.
 */
const holds = new WeakMap();

// The keys that open a dropdown's list (Alt with the arrows too)
const OPENING_KEYS = new Set([' ', 'Enter', 'ArrowDown', 'ArrowUp', 'F4']);

export function holdScrollWhileOpen(select) {
  const held = holds.get(select);
  if (held) return held;
  const doc = select.ownerDocument;
  const kept = [];
  for (let box = select.parentElement; box; box = box.parentElement) kept.push([box, box.scrollTop, box.scrollLeft]);
  const root = doc.scrollingElement;
  if (root && !kept.some(([box]) => box === root)) kept.push([root, root.scrollTop, root.scrollLeft]);

  const putBack = () => {
    for (const [box, top, left] of kept) {
      if (box.scrollTop !== top) box.scrollTop = top;
      if (box.scrollLeft !== left) box.scrollLeft = left;
    }
  };
  const inside = (node) => Boolean(node) && (node === select || select.contains(node));
  const onElsewhere = (event) => {
    if (!inside(event.target)) release();
  };
  const onFocusOut = (event) => {
    if (inside(event.relatedTarget)) return;
    if (event.relatedTarget) {
      release();
      return;
    }
    // Focus going nowhere we can see: still gone a moment later (after the list's own focus)?
    const check = () => {
      if (!inside(doc.activeElement)) release();
    };
    const frame = doc.defaultView?.requestAnimationFrame;
    if (frame) frame(() => frame(check));
    else setTimeout(check, 50);
  };
  const release = () => {
    if (holds.get(select) !== release) return;
    holds.delete(select);
    doc.removeEventListener('scroll', putBack, true);
    doc.removeEventListener('wheel', onElsewhere, true);
    doc.removeEventListener('touchmove', onElsewhere, true);
    doc.removeEventListener('pointerdown', onElsewhere, true);
    select.removeEventListener('change', release);
    select.removeEventListener('focusout', onFocusOut);
  };

  holds.set(select, release);
  // Scroll events don't bubble: caught on their way down instead
  doc.addEventListener('scroll', putBack, true);
  doc.addEventListener('wheel', onElsewhere, { capture: true, passive: true });
  doc.addEventListener('touchmove', onElsewhere, { capture: true, passive: true });
  doc.addEventListener('pointerdown', onElsewhere, true);
  select.addEventListener('change', release);
  select.addEventListener('focusout', onFocusOut);
  return release;
}

/**
 * For a box's `onPointerDownCapture` and `onKeyDownCapture`: a press (the main button) or an
 * opening key on a dropdown in it holds the boxes round that dropdown while its list is open.
 */
export function holdScrollOnOpen(event) {
  const select = typeof event.target?.closest === 'function' ? event.target.closest('select') : null;
  if (!select || select.disabled) return;
  if (event.type === 'keydown' && !OPENING_KEYS.has(event.key)) return;
  if (event.type === 'pointerdown' && event.button > 0) return;
  holdScrollWhileOpen(select);
}
