import { useEffect, useState } from 'react';
// Utils
import { ACCOUNT_SECTIONS, currentSection, sectionHeadingId, sectionId } from '@/utils/account/accountSections';

/**
 * The account section being read (utils/account/accountSections.js `currentSection`), worked out
 * again as the page scrolls or the window changes size, once a frame at most; null until the
 * page has drawn (the first render reads no window).
 */
export default function useAccountSection() {
  const [current, setCurrent] = useState(null);
  useEffect(() => {
    let frame = 0;
    const measure = () => {
      frame = 0;
      const cards = ACCOUNT_SECTIONS.map((section) => document.getElementById(sectionId(section.id))).filter(Boolean);
      const tops = cards.map((card) => card.getBoundingClientRect().top);
      const page = document.documentElement;
      const atEnd = window.scrollY > 0 && window.innerHeight + window.scrollY >= page.scrollHeight - 2;
      setCurrent(currentSection(tops, window.innerHeight / 3, atEnd));
    };
    const later = () => {
      if (!frame) frame = requestAnimationFrame(measure);
    };
    measure();
    window.addEventListener('scroll', later, { passive: true });
    window.addEventListener('resize', later);
    return () => {
      window.removeEventListener('scroll', later);
      window.removeEventListener('resize', later);
      if (frame) cancelAnimationFrame(frame);
    };
  }, []);
  return current;
}

// How long a jump keeps its card in place while the sections above it are still loading
export const HOLD_MS = 8000;
// How long a smooth scroll is taken to last where the browser has no `scrollend`
const SMOOTH_MS = 1000;
// The person scrolling or moving on themselves: the card is theirs to leave
const PERSON_MOVES = ['wheel', 'touchstart', 'keydown', 'pointerdown'];

let stopHolding = null;

/**
 * Keeps `card` where a jump put it while the page above it changes size (21 Dec 2026: the
 * account's sections fill in just after its title shows, "Your plan" alone growing by about
 * 1,200px, and the browser's scroll anchoring didn't hold the view, so a jump made in that moment
 * ended far above the card). Each time the card is moved down or up the page it's scrolled to
 * again, at once (smoothly while the jump's own smooth scroll is still going), until the person
 * scrolls, presses a key or touches the page, another jump starts, or HOLD_MS has passed.
 */
function holdInPlace(card, smooth) {
  stopHolding?.();
  if (typeof ResizeObserver !== 'function') return;
  const page = card.closest('[data-account-layout]') ?? document.body;
  const pageTop = () => card.getBoundingClientRect().top + window.scrollY;
  let top = pageTop();
  let moving = smooth;
  const settled = () => {
    moving = false;
  };
  const observer = new ResizeObserver(() => {
    if (!card.isConnected) {
      stop();
      return;
    }
    const now = pageTop();
    if (Math.abs(now - top) < 1) return;
    top = now;
    card.scrollIntoView?.({ behavior: moving ? 'smooth' : 'instant', block: 'start' });
  });
  const timer = setTimeout(stop, HOLD_MS);
  const smoothTimer = smooth ? setTimeout(settled, SMOOTH_MS) : 0;
  function stop() {
    observer.disconnect();
    clearTimeout(timer);
    clearTimeout(smoothTimer);
    window.removeEventListener('scrollend', settled);
    for (const type of PERSON_MOVES) window.removeEventListener(type, stop, true);
    if (stopHolding === stop) stopHolding = null;
  }
  stopHolding = stop;
  window.addEventListener('scrollend', settled);
  for (const type of PERSON_MOVES) window.addEventListener(type, stop, { capture: true, passive: true });
  observer.observe(page);
}

/**
 * Scrolls to a section's card (smoothly unless motion is reduced, or at once with `instant`: a
 * page arriving there, as back from Stripe's Checkout), focuses its heading, and keeps the card
 * there while the sections above it finish loading (holdInPlace).
 */
export function goToAccountSection(id, { instant = false } = {}) {
  const card = document.getElementById(sectionId(id));
  if (!card) return;
  const still = instant || window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  // "instant", not "auto": "auto" takes the page's own smooth scrolling (index.css)
  card.scrollIntoView?.({ behavior: still ? 'instant' : 'smooth', block: 'start' });
  document.getElementById(sectionHeadingId(id))?.focus({ preventScroll: true });
  holdInPlace(card, !still);
}
