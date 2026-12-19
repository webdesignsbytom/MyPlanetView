import React from 'react';
// Components
import IconStamp from '@/components/common/IconStamp';

// A cookie with a bite out of its top right and three crumbs beside the bite. Its chips are
// holes (even-odd), so the stamp's paper shows through them. Drawn in the text's colour.
const COOKIE_PATHS = [
  // The cookie (radius 26 round 32,32), its bite three scallops between -85° and -5°, their
  // cusps a fifth of the way in
  'M57.9 29.73A26 26 0 1 1 34.27 6.1A7.5 7.5 0 0 0 42.51 14.98A5.5 5.5 0 0 0 49.02 21.49A7.5 7.5 0 0 0 57.9 29.73Z',
  // Its chips
  'M18.6 24a3.4 3.4 0 1 0 6.8 0a3.4 3.4 0 1 0 -6.8 0Z',
  'M33.4 21a2.6 2.6 0 1 0 5.2 0a2.6 2.6 0 1 0 -5.2 0Z',
  'M41 33a3 3 0 1 0 6 0a3 3 0 1 0 -6 0Z',
  'M24.2 37a2.8 2.8 0 1 0 5.6 0a2.8 2.8 0 1 0 -5.6 0Z',
  'M14.6 44a2.4 2.4 0 1 0 4.8 0a2.4 2.4 0 1 0 -4.8 0Z',
  'M33.8 47a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0 -6.4 0Z',
  'M46 44a2 2 0 1 0 4 0a2 2 0 1 0 -4 0Z',
  'M11.2 31a1.8 1.8 0 1 0 3.6 0a1.8 1.8 0 1 0 -3.6 0Z',
  // The crumbs
  'M50.7 8a1.8 1.8 0 1 0 3.6 0a1.8 1.8 0 1 0 -3.6 0Z',
  'M58.3 14.5a1.2 1.2 0 1 0 2.4 0a1.2 1.2 0 1 0 -2.4 0Z',
  'M60.1 23a0.9 0.9 0 1 0 1.8 0a0.9 0.9 0 1 0 -1.8 0Z',
].join('');

/**
 * The cookie panel's stamp (19 Dec 2026, the user's wish: "a cool icon in the cookie panel"):
 * the site's round, tilted rubber stamp (IconStamp) with a bitten cookie in it, gold on the
 * navy, navy on the cream. Decorative: hidden from screen readers. It fills its box's width.
 */
function CookieStamp() {
  const cookie = (
    <svg viewBox='5 3 58 58' fill='currentColor' fillRule='evenodd' focusable='false' data-cookie-icon=''>
      <path d={COOKIE_PATHS} />
    </svg>
  );
  return <IconStamp icon={cookie} large />;
}

export default CookieStamp;
