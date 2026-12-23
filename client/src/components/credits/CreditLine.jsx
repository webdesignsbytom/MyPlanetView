import React from 'react';
import NewTabHint from '@/components/common/NewTabHint';

// A credit's link to another site, in a new tab as the credits under the photos are
function OutLink({ href, className, children }) {
  if (!href) return children;
  return (
    <a href={href} target='_blank' rel='noopener noreferrer' className={className}>
      {children}
      <NewTabHint />
    </a>
  );
}

/**
 * A photo's credit as under the photo itself, "Photo: <author>, <licence>", the author linked to
 * the photo's own page and the licence to its text: on the credits page's rows (CreditRow) and
 * under a photo opened full screen (CreditPhotoViewer). `linkClass` the links' look there.
 */
function CreditLine({ item, linkClass, className = '' }) {
  return (
    <p className={`[overflow-wrap:anywhere] ${className}`} data-credit-line=''>
      {item.word || 'Photo'}:{' '}
      <OutLink href={item.source} className={linkClass}>
        {item.author || 'Wikimedia Commons'}
      </OutLink>
      {item.licence ? ', ' : null}
      {item.licence ? (
        <OutLink href={item.licenceUrl} className={linkClass}>
          {item.licence}
        </OutLink>
      ) : null}
    </p>
  );
}

export default CreditLine;
