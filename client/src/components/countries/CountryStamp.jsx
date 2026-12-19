import React from 'react';
// Utils
import { guideStampFoot } from '@/utils/countries/guideStamp';
// Components
import EntryStamp from '@/components/passport/EntryStamp';

/**
 * A country guide's stamp, in the room under its Overview heading (19 Dec 2026, the user's wishes:
 * it was a round stamp on the top's prints, then "a proper stamp design like the one you get for
 * visiting a country"): the passport's own entry stamp (EntryStamp: "MY PLANET VIEW · ENTRY", the
 * country's name in its band with its own name under it, tilted as its passport stamp is), its
 * day's line the guide's greeting in the country's words ("OLÁ · BEM-VINDO", guideStamp.js), in
 * red ink on the page's ground (`guide-stamp-ink`). Decorative (hidden from screen readers): the
 * h1 and summary say it all.
 */
function CountryStamp({ code, lines = [] }) {
  if (!code) return null;
  return (
    <span className='grid w-40 sm:w-52 lg:w-72' data-guide-stamp=''>
      <EntryStamp countryCode={code} foot={guideStampFoot(code, lines)} inkClass='guide-stamp-ink' />
    </span>
  );
}

export default CountryStamp;
