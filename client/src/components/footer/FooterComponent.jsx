import React from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Data
import { FooterLinkGroups } from '@/utils/data/footerData';
// Components
import FooterLogoSection from './FooterLogoSection';
import FooterNavSection from './FooterNavSection';
import FooterContactSection from './FooterContactSection';
import FooterCopyrightSection from './FooterCopyrightSection';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import { useAtlasLook } from '@/components/site/siteLook';

// The site footer as a piece of travel paperwork: aged parchment inside the shared
// ticket-edge, link columns in the travel face, a dashed perforation above the small print.
// A signed-in visitor's "Your map" column links to their map and account instead of
// sign-up and log-in (the pre-rendered pages are built signed out).
// On a page in the atlas look (SitePage) it's a band across the foot of the page, as dark as
// the top bar, under a gold line: the name in spaced gold capitals instead of the logo, the
// columns' headings in small gold capitals (3 Dec 2026, the user's wish: the atlas look). Since
// 19 Dec 2026 (the user's wishes) the company's stamp, the contact page's passport office stamp,
// in gold at the top in the middle (data-footer-stamp), and a thin gold dashed line all round just
// inside its edge (an outline 4px in, data-footer-dashed).
function FooterComponent() {
  const { user } = useAuth();
  const atlas = useAtlasLook();
  return (
    <footer
      role='contentinfo'
      aria-label={`${CompanyName} site footer`}
      data-atlas-footer={atlas ? '' : undefined}
      className={
        atlas
          ? 'grid w-full justify-items-center border-t border-atlas-gold-muted/40 bg-atlas-bar text-atlas-cream outline-1 -outline-offset-4 outline-atlas-gold-muted/60 outline-dashed no__highlights'
          : 'ticket-edge paper-aged grid overflow-hidden rounded-lg text-poster-ink no__highlights'
      }
      data-footer-dashed={atlas ? '' : undefined}
    >
      {atlas ? (
        <div className='grid w-full justify-items-center px-6 pt-10' data-footer-stamp=''>
          <PassportOfficeStamp ink='text-atlas-gold' className='max-w-32 sm:max-w-36' />
        </div>
      ) : null}
      {/* Two columns of links from phones up (16 Nov 2026, the user's wish), the logo across
          both above them (centred on phones) */}
      <div
        className={`grid w-full grid-cols-2 gap-x-6 gap-y-10 px-6 sm:gap-x-10 sm:px-8 lg:grid-cols-4 xl:grid-cols-[minmax(0,1.4fr)_repeat(3,minmax(0,1fr))_minmax(0,1.4fr)] ${
          atlas ? 'max-w-6xl pb-10 pt-8' : 'py-10'
        }`}
      >
        <div className='col-span-2 lg:col-span-4 xl:col-span-1'>
          <FooterLogoSection />
        </div>
        {FooterLinkGroups.map(({ id, title, links, signedInLinks }) => (
          <FooterNavSection key={id} id={id} title={title} links={user && signedInLinks ? signedInLinks : links} />
        ))}
        <FooterContactSection />
      </div>
      <FooterCopyrightSection />
    </footer>
  );
}

export default FooterComponent;
