import React from 'react';
// Constants
import { CompanyEmailAddress, CompanyName } from '@/utils/constants/constants';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import { useAtlasLook } from '@/components/site/siteLook';
import { ATLAS_HEADING } from './footerLook';

// The address may wrap after the @ (a phone's half-width column), not mid-word
const [emailUser, emailDomain] = CompanyEmailAddress.split('@');

// How to reach us (the email address alone: no operator or town, the user's wish)
function FooterContactSection() {
  const atlas = useAtlasLook();
  return (
    <section className='grid content-start gap-y-3' aria-labelledby='footer-contact'>
      <h2 id='footer-contact' className={atlas ? ATLAS_HEADING : 'font-travel text-xl tracking-wide'}>
        Contact
      </h2>

      <address className='grid gap-y-2 text-sm not-italic'>
        <AppAnchor
          href={`mailto:${CompanyEmailAddress}`}
          ariaLabel={`Email ${CompanyName}`}
          // 24 px tall at least (audit 2, D1)
          className='py-0.5 hover:text-poster-red-deep hover:underline break-words'
        >
          {emailUser}@<wbr />
          {emailDomain}
        </AppAnchor>
      </address>
    </section>
  );
}

export default FooterContactSection;
