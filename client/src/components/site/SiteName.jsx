import React from 'react';
// Utils
import { compassStar } from '@/utils/layout/roundStamp';

/**
 * The site's name in the bar (21 Dec 2026, the user's pick from the design lab's "The bar's name",
 * its fourth, "Round seal and the name"; the rectangular rubber stamp, SiteStamp, before): a small
 * round gold seal with a compass star, tilted as a stamp pressed by hand, beside the name in gold
 * capitals over "Travel map" in small ones. It sits inside the bar's dashed lines. Decoration and
 * words for sighted readers: the link round it carries the name (aria-label), so it's hidden from
 * screen readers. Sized and coloured by styles/siteBar.css.
 */
function SiteName() {
  return (
    <span aria-hidden='true' className='site-name' data-site-name=''>
      <svg viewBox='0 0 40 40' focusable='false' className='site-seal' data-site-seal=''>
        <circle cx='20' cy='20' r='18.5' fill='none' stroke='currentColor' strokeWidth='2' />
        <circle cx='20' cy='20' r='15' fill='none' stroke='currentColor' strokeWidth='0.9' />
        <path d={compassStar(20, 20, 11.5)} fill='currentColor' />
      </svg>
      <span className='site-name-lines'>
        <span className='site-name-title'>My Planet View</span>
        <span className='site-name-kicker'>Travel map</span>
      </span>
    </span>
  );
}

export default SiteName;
