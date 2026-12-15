// No focus ring after a click or a tap, anywhere on the site (15 Dec 2026, the user's wish: "things
// i do by accident keep causing these boxes to appear around headers or buttons"). A browser
// draws the ring (:focus-visible) on whatever has focus once a key is pressed, so a click then
// any key, a screenshot's shortcut too, drew one round the button clicked. Here, whatever gets
// focus while the last thing done was a press (mouse, touch or pen) is marked
// `data-pointer-focus` until it loses focus, and index.css hides the ring on it. Moving with the
// keyboard (Tab, the arrows, Home, End, Page Up and Down) unmarks what it moves to, so keyboard
// users always see where they are. Text fields are never marked: their focus shows where the
// typing goes. The map's SVGs and a few buttons mark themselves the same way on a press
// (utils/map/pointerFocus.js); the two agree.

export const POINTER_FOCUS_ATTRIBUTE = 'data-pointer-focus';

// The keys that move focus round the page, and so say the keyboard is in use
const NAVIGATION_KEYS = new Set(['Tab', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Home', 'End', 'PageUp', 'PageDown']);

// Inputs that take typing (every type but these), text areas and editable text
const NOT_TYPED = new Set(['checkbox', 'radio', 'range', 'button', 'submit', 'reset', 'color', 'file', 'image']);

/** Whether `el` is somewhere to type, whose focus should always show. */
export function isTextEntry(el) {
  if (!el || el.nodeType !== 1) return false;
  const tag = el.tagName.toLowerCase();
  if (tag === 'textarea') return true;
  if (tag === 'input') return !NOT_TYPED.has((el.getAttribute('type') || 'text').toLowerCase());
  return el.isContentEditable === true;
}

/**
 * Starts watching `doc` (the page's document). -> a function that stops it. The listeners are
 * on the capture phase, so a component stopping an event's spread can't hide it.
 */
export function installPointerFocusRing(doc = typeof document === 'undefined' ? null : document) {
  if (!doc) return () => {};
  let pointer = false;

  const onPointerDown = () => {
    pointer = true;
  };
  const onKeyDown = (event) => {
    if (NAVIGATION_KEYS.has(event.key)) pointer = false;
  };
  const onFocusIn = (event) => {
    const el = event.target;
    if (!el || el.nodeType !== 1) return;
    if (pointer && !isTextEntry(el)) el.setAttribute(POINTER_FOCUS_ATTRIBUTE, '');
    else el.removeAttribute(POINTER_FOCUS_ATTRIBUTE);
  };
  const onFocusOut = (event) => {
    const el = event.target;
    if (el && el.nodeType === 1) el.removeAttribute(POINTER_FOCUS_ATTRIBUTE);
  };

  doc.addEventListener('pointerdown', onPointerDown, true);
  doc.addEventListener('keydown', onKeyDown, true);
  doc.addEventListener('focusin', onFocusIn, true);
  doc.addEventListener('focusout', onFocusOut, true);
  return () => {
    doc.removeEventListener('pointerdown', onPointerDown, true);
    doc.removeEventListener('keydown', onKeyDown, true);
    doc.removeEventListener('focusin', onFocusIn, true);
    doc.removeEventListener('focusout', onFocusOut, true);
  };
}
