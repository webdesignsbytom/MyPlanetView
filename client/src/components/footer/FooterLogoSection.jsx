import React from 'react';
// Constants
import { CompanyTagLine, CompanyName } from '@/utils/constants/constants';
// Components
import BrandWordmark from '@/components/common/BrandWordmark';
import SocialMediaCTA from '@/components/socialMedia/SocialMediaCTA';
import { useAtlasLook } from '@/components/site/siteLook';

// The wordmark, tagline and (once there are any) social links; centred on phones. In the atlas
// look the name is spaced gold capitals, as the top bar's (the user's wish: no logo there)
function FooterLogoSection() {
  const atlas = useAtlasLook();
  if (atlas) {
    return (
      <section className='grid content-start gap-y-3 max-sm:justify-items-center max-sm:text-center' aria-labelledby='footer-brand'>
        <h2 id='footer-brand' className='text-base uppercase tracking-[0.24em] text-atlas-title'>
          {CompanyName}
        </h2>
        <p className='text-lg italic text-atlas-cream/85'>{CompanyTagLine}</p>
        <SocialMediaCTA socialClassName='text-2xl text-atlas-gold hover:text-atlas-gold-bright' />
      </section>
    );
  }
  return (
    <section className='grid content-start gap-y-3 max-sm:justify-items-center max-sm:text-center' aria-labelledby='footer-brand'>
      <h2 id='footer-brand' className='sr-only'>
        {CompanyName}
      </h2>
      <BrandWordmark size='lg' />
      <p className='font-travel text-xl opacity-80'>{CompanyTagLine}</p>
      <SocialMediaCTA socialClassName='text-2xl text-poster-ink hover:text-poster-red-deep' />
    </section>
  );
}

export default FooterLogoSection;
