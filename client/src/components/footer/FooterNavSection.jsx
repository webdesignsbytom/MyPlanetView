import React from 'react';
// Components
import AppLink from '@/components/common/AppLink';
// Utils
import { openCookieSettings } from '@/utils/analytics/consent';
import { useAtlasLook } from '@/components/site/siteLook';
import { ATLAS_HEADING } from './footerLook';

// 24 px tall at least, by padding (WCAG 2.2 target size; audit 2, 22 Dec 2026, D1)
const linkClass = 'inline-block py-0.5 text-sm hover:text-poster-red-deep hover:underline';
const ACTIONS = { 'cookie-settings': openCookieSettings };

// One titled column of footer links (groups in utils/data/footerData.js)
function FooterNavSection({ id, title, links }) {
  const atlas = useAtlasLook();
  return (
    <nav className='grid content-start gap-y-3' aria-labelledby={id}>
      <h2 id={id} className={atlas ? ATLAS_HEADING : 'font-travel text-xl tracking-wide'}>
        {title}
      </h2>

      <ul className='grid gap-y-2' role='list'>
        {links.map(({ name, route, action }) => (
          <li key={route || action}>
            {action ? (
              <button type='button' onClick={ACTIONS[action]} className={`${linkClass} cursor-pointer text-left`}>
                {name}
              </button>
            ) : (
              <AppLink to={route} label={name} className={linkClass} />
            )}
          </li>
        ))}
      </ul>
    </nav>
  );
}

export default FooterNavSection;
