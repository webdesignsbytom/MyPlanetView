import React from 'react';
import { Link } from 'react-router-dom';
import { FaPassport } from 'react-icons/fa';
// Utils
import { mapActionClass } from '@/utils/map/mapActionClass';

// "Open passport" in a map panel (24 Nov 2026, the user's wish: the country list and Where to
// go next), the size of the panel's buttons. `href` is the map's passport, its own address or
// through the share link. `label` its words (Where to go next's "Passport", 19 Dec 2026, the
// user's wish), `smallOnPhone` its lettering a size smaller on a phone (mapActionClass).
function PassportLink({ href, label = 'Open passport', smallOnPhone = false }) {
  return (
    <Link to={href} className={mapActionClass({ quiet: true, smallOnPhone })} data-passport-link>
      <FaPassport aria-hidden='true' className='self-center' />
      <span>{label}</span>
    </Link>
  );
}

export default PassportLink;
