import React, { useRef } from 'react';
// Hooks
import useHugWrappedWords from '@/hooks/useHugWrappedWords';

// Its words' size and the lines' length: a page's top, or a card's heading. From sm the words keep
// to one line, and long ones take room from the lines
const SIZES = {
  large: 'grid-cols-[2rem_auto_2rem] text-xs sm:grid-cols-[minmax(1rem,3.5rem)_auto_minmax(1rem,3.5rem)] sm:text-base',
  small: 'grid-cols-[1.5rem_auto_2.5rem] text-xs sm:grid-cols-[minmax(1rem,2rem)_auto_minmax(1rem,3.5rem)] sm:text-sm',
};

/**
 * A small heading's kicker between two gold lines, in spaced capitals ("— ONE DAY, SOMEDAY —"):
 * the bucket list's and the FAQ's tops (components/common/PrintsHero.jsx) and the FAQ's question
 * cards. `line` is the lines' colour class.
 * Each line is as far from the words as the other (20 Dec 2026, the user's report): words that
 * wrap (on a phone) are given the width of their longest line (useHugWrappedWords), and the last
 * letter's own spacing, blank, hangs into the gap (`-me-[var(--tracking-xl)]`).
 */
function LinedKicker({ children, line = 'bg-atlas-gold-muted', size = 'large', className = '' }) {
  const wordsRef = useRef(null);
  useHugWrappedWords(wordsRef, typeof children === 'string' ? children : null);
  return (
    <p className={`grid items-center gap-3 uppercase tracking-xl ${SIZES[size] || SIZES.large} ${className}`}>
      <span aria-hidden='true' className={`h-0.5 ${line}`} />
      <span ref={wordsRef} data-kicker-words='' className='-me-[var(--tracking-xl)] sm:whitespace-nowrap'>
        {children}
      </span>
      <span aria-hidden='true' className={`h-0.5 ${line}`} />
    </p>
  );
}

export default LinedKicker;
