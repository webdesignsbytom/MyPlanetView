import React from 'react';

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
 */
function LinedKicker({ children, line = 'bg-atlas-gold-muted', size = 'large', className = '' }) {
  return (
    <p className={`grid items-center gap-3 uppercase tracking-xl ${SIZES[size] || SIZES.large} ${className}`}>
      <span aria-hidden='true' className={`h-0.5 ${line}`} />
      <span className='sm:whitespace-nowrap'>{children}</span>
      <span aria-hidden='true' className={`h-0.5 ${line}`} />
    </p>
  );
}

export default LinedKicker;
