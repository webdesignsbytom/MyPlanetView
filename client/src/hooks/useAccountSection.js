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

/** Scrolls to a section's card (smoothly unless motion is reduced) and focuses its heading. */
export function goToAccountSection(id) {
  const card = document.getElementById(sectionId(id));
  if (!card) return;
  const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  card.scrollIntoView?.({ behavior: still ? 'auto' : 'smooth', block: 'start' });
  document.getElementById(sectionHeadingId(id))?.focus({ preventScroll: true });
}
