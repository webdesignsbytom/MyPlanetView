import { useCallback, useEffect, useState } from 'react';
import { BACKGROUND_KEY, FIRST_BACKGROUND, backgroundChoice, stepBackground } from '@/utils/homeDraft/backgroundChoices';

// Keys typed into these, or held with a modifier, are never a change of picture
const TYPING = 'input, textarea, select, [contenteditable="true"]';

/**
 * The picture the home page's dev copy is trying behind its hero (dev only, /dev/home; 27 Nov
 * 2026, the user's wish): `[id, choose]`. Kept in localStorage for the next visit (read in an effect, so
 * the first render is the first picture's). The ← and → keys anywhere on the page change it, so it
 * can be flicked through while the hero fills the screen, with no button over it; never while
 * typing, with a modifier held, or while a dialog (a destination's photo) is open.
 */
export default function useHeroBackground() {
  const [id, setId] = useState(FIRST_BACKGROUND);

  useEffect(() => {
    try {
      const saved = localStorage.getItem(BACKGROUND_KEY);
      if (saved && backgroundChoice(saved).id === saved) setId(saved);
    } catch {
      // Storage blocked: the first picture
    }
  }, []);

  const choose = useCallback((next) => {
    const chosen = backgroundChoice(next).id;
    setId(chosen);
    try {
      localStorage.setItem(BACKGROUND_KEY, chosen);
    } catch {
      // Storage blocked: kept for this visit only
    }
  }, []);

  useEffect(() => {
    const onKey = (event) => {
      const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
      if (!step || event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      if (event.target instanceof Element && event.target.closest(TYPING)) return;
      if (document.querySelector('dialog[open]')) return;
      event.preventDefault();
      setId((current) => {
        const next = stepBackground(current, step);
        try {
          localStorage.setItem(BACKGROUND_KEY, next);
        } catch {
          // Storage blocked: kept for this visit only
        }
        return next;
      });
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  return [id, choose];
}
