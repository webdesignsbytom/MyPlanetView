import React from 'react';
// Components
import Medal from '@/components/common/Medal';
// Utils
import { MEDAL_LABELS } from '@/utils/vs/vsWords';

/**
 * A medal in Vs mode (26 Nov 2026): the medal's disc in its metal (components/common/Medal.jsx,
 * the country collections' medal; 19 Dec 2026), named for screen readers ("Gold"). `className`
 * sizes it.
 */
function VsMedal({ medal, className = 'h-7 w-7' }) {
  if (!medal) return null;
  return (
    <span role='img' aria-label={MEDAL_LABELS[medal]} data-medal={medal} className={`inline-grid shrink-0 ${className}`}>
      <Medal tier={medal} className='size-full' />
    </span>
  );
}

export default VsMedal;
