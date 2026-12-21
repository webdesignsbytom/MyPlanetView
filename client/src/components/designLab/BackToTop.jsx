import React, { useEffect, useState } from 'react';
// Icons
import { FiArrowUp } from 'react-icons/fi';

// How far down the page has to be before the button shows, so it never covers the lab's top
const SHOW_AFTER_PX = 600;

/**
 * The design lab's "Back to top" (22 Dec 2026, the user's wish): a blue button fixed at the
 * window's bottom right once the page is scrolled down, back to the page's top and its section
 * buttons. Focus goes to the page's main, as after a change of page, so the keyboard starts
 * from the top too.
 */
function BackToTop() {
  const [shown, setShown] = useState(false);

  useEffect(() => {
    const check = () => setShown(window.scrollY > SHOW_AFTER_PX);
    check();
    window.addEventListener('scroll', check, { passive: true });
    return () => window.removeEventListener('scroll', check);
  }, []);

  if (!shown) return null;

  const goUp = () => {
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: still ? 'auto' : 'smooth' });
    document.getElementById('main-content')?.focus({ preventScroll: true });
  };

  return (
    <button type='button' onClick={goUp} className='btn-paper fixed right-6 bottom-6 z-40 grid-flow-col gap-2 [--btn-size:1rem]' data-lab-back-to-top=''>
      <FiArrowUp aria-hidden='true' />
      <span>Back to top</span>
    </button>
  );
}

export default BackToTop;
