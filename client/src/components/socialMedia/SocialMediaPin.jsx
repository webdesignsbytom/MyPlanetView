import React from 'react';
// Components
import AppAnchor from '@/components/common/AppAnchor';
// Utils
import { NEW_TAB_WORDS } from '@/utils/layout/newTab';

// The social links' own labels say "in a new tab" (utils/data/socialMediaData.jsx); one without a
// label says it too (audit 3, 23 Dec 2026, D1)
function SocialMediaPin({
  serviceName,
  icon,
  url,
  ariaLabel,
  title,
  className = '',
}) {
  return (
    <li>
      <AppAnchor
        href={url}
        target='_blank'
        rel='noreferrer'
        ariaLabel={ariaLabel || `Open ${serviceName}${NEW_TAB_WORDS}`}
        titleAttr={title || serviceName}
        className={`p-2 grid items-center justify-center ${className}`}
      >
        <div className='grid items-center justify-center'>{icon}</div>
      </AppAnchor>
    </li>
  );
}

export default SocialMediaPin;
