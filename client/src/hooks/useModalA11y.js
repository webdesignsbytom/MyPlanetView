import { useEffect, useRef } from 'react';
// Utils
import { lockBodyScroll } from '@/utils/layout/bodyScrollLock';

// What Tab could land on. A details' own summary is one (the browser stops there), and a hidden
// input never is; canTakeTab then drops what's folded away, hidden or switched off
const FOCUSABLE =
  'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), details > summary:first-of-type, [tabindex]:not([tabindex="-1"])';

/**
 * Whether Tab can land on `el`, one of the dialog's FOCUSABLE matches (1 Jan 2027, the browser
 * test run's finding 47: the share dialog counted the 19 controls in its folded-up rows, so its
 * "last" was a hidden "Delete Europe highlights" that never took focus, Tab was never sent back
 * to the top, and it went out through the map page's 25 controls behind). Skipped: anything
 * switched off (a disabled fieldset's too) or out of the tab order; inside `hidden`, `inert` or
 * `aria-hidden="true"`; inside a closed details, all but that details' own summary; and
 * `display: none` or `visibility: hidden`. Read from attributes and the computed style, never
 * from layout (offsetParent, getClientRects), so jsdom's tests and the browsers agree. Only the
 * dialog's own part of the tree is read: whatever holds the dialog isn't its business.
 */
function canTakeTab(el, root) {
  if (el.matches(':disabled')) return false;
  const tabIndex = el.getAttribute('tabindex');
  if (tabIndex !== null && Number(tabIndex) < 0) return false;
  const view = el.ownerDocument?.defaultView;
  // visibility is inherited, so the control's own value covers every box round it
  if (view?.getComputedStyle(el).visibility === 'hidden') return false;
  for (let node = el; node && node !== root; node = node.parentElement) {
    if (node.hasAttribute('hidden') || node.hasAttribute('inert') || node.getAttribute('aria-hidden') === 'true') return false;
    if (node !== el && node.localName === 'details' && !node.open) {
      const summary = Array.from(node.children).find((child) => child.localName === 'summary');
      if (!summary?.contains(el)) return false;
    }
    if (view?.getComputedStyle(node).display === 'none') return false;
  }
  return true;
}

// The first and last controls Tab can land on, read from each end (a long dialog reads only
// as far as it needs, on each press of Tab)
function tabEnds(root) {
  const list = Array.from(root?.querySelectorAll(FOCUSABLE) || []);
  let first = null;
  let last = null;
  for (let i = 0; i < list.length; i += 1) {
    if (canTakeTab(list[i], root)) {
      first = list[i];
      break;
    }
  }
  for (let i = list.length - 1; first && i >= 0; i -= 1) {
    if (canTakeTab(list[i], root)) {
      last = list[i];
      break;
    }
  }
  return { first, last };
}

// The open modals, newest last: only the top one answers Escape and Tab, so a dialog
// opened from inside another (a confirmation over the share dialog) closes on its own
const openModals = [];

/**
 * What every modal needs (from NextDummy): lock the page behind it, focus its first
 * control, keep Tab inside it, close on Escape, and hand focus back on close.
 * Returns the ref for the dialog element.
 */
export default function useModalA11y(onClose, { open = true } = {}) {
  const dialogRef = useRef(null);
  const previouslyFocusedRef = useRef(null);
  const onCloseRef = useRef(onClose);

  useEffect(() => {
    onCloseRef.current = onClose;
  }, [onClose]);

  useEffect(() => {
    if (!open) return undefined;

    const token = {};
    openModals.push(token);
    previouslyFocusedRef.current = document.activeElement;

    const releaseScroll = lockBodyScroll();

    tabEnds(dialogRef.current).first?.focus?.();

    const onKeyDown = (e) => {
      if (openModals[openModals.length - 1] !== token) return;
      if (e.key === 'Escape') {
        e.preventDefault();
        onCloseRef.current?.();
        return;
      }
      if (e.key !== 'Tab') return;

      const { first, last } = tabEnds(dialogRef.current);
      if (!first) return;

      if (e.shiftKey && document.activeElement === first) {
        last.focus();
        e.preventDefault();
      } else if (!e.shiftKey && document.activeElement === last) {
        first.focus();
        e.preventDefault();
      }
    };

    // Capture phase, so a stray handler inside the dialog cannot swallow Escape.
    document.addEventListener('keydown', onKeyDown, true);

    return () => {
      openModals.splice(openModals.indexOf(token), 1);
      releaseScroll();
      document.removeEventListener('keydown', onKeyDown, true);
      // Only to an element still on the page: a dialog closed together with the one it was
      // opened from would hand focus to a button that's gone, after the outer one had given
      // it back to its own opener
      const opener = previouslyFocusedRef.current;
      if (opener?.isConnected) opener.focus?.();
    };
  }, [open]);

  return dialogRef;
}
