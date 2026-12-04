import React from 'react';
// Components
import { useAtlasLook } from '@/components/site/siteLook';

// The stamp's colours: deep red on cream in the poster look; on a page in the atlas look (the
// country guides, their Travel Desk) bright gold on the deep navy, as the atlas paperwork's
// cream and red-deep would be gold on cream there
const LOOKS = {
  poster: 'border-poster-red-deep bg-poster-cream text-poster-red-deep',
  atlas: 'border-atlas-gold bg-atlas-deep text-atlas-gold-bright',
};

// The "Ad" on every offer card, as a small rubber stamp (UK advertising rules: an ad must
// be obviously an ad). Hidden from screen readers only because the card's link says
// "Ad: …" first, so it isn't heard twice.
function AdStamp({ className = '' }) {
  const look = useAtlasLook() ? LOOKS.atlas : LOOKS.poster;
  return (
    <span
      aria-hidden='true'
      data-ad-stamp=''
      className={`grid place-items-center border-2 ${look} px-1.5 font-travel text-xs uppercase leading-tight tracking-wide shadow-paper ${className}`}
    >
      Ad
    </span>
  );
}

export default AdStamp;
