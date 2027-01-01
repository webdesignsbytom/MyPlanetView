import React from 'react';
// Components
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';

// How wide the round stamp is, by where it's shown
const SIZES = {
  md: 'w-16',
  lg: 'w-32',
  xl: 'w-full max-w-32',
};

// The My Planet View logo: the passport office stamp, the site's name round its top (26 Dec 2026,
// the user's word: the stamp is the logo; it replaced the traveller artwork, whose files are
// gone). It's decorative here: what holds it names it (the nav's home links say "<name>
// homepage", the footer has its own heading). size: 'md' (the navbar), 'lg' (the footer), 'xl'
// (the nav column, as wide as the column allows).
function BrandWordmark({ size = 'md' }) {
  return (
    <div className={`grid ${SIZES[size]}`} data-brand-logo=''>
      <PassportOfficeStamp />
    </div>
  );
}

export default BrandWordmark;
