import React from 'react';
// Constants
import { CompanyTagLine, CompanyName } from '@/utils/constants/constants';
// Components
import BrandWordmark from '@/components/common/BrandWordmark';
import SocialMediaCTA from '@/components/socialMedia/SocialMediaCTA';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import { useAtlasLook } from '@/components/site/siteLook';

// The wordmark, tagline and (once there are any) social links; centred on phones. In the atlas
// look the name is spaced gold capitals, as the top bar's (the user's wish: no logo there), and
// the company's stamp, the contact page's passport office stamp in gold (data-footer-stamp): from
// xl, where this is the footer's left column, under the words (20 Dec 2026, the user's wish: "the
// logo on large screens is supposed to go on the left hand column under the text"); below xl,
// where this runs across the footer, at the top in the middle (19 Dec 2026). It's hidden from
// screen readers, so only its look moves.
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
        <div
          className='grid w-full max-w-32 justify-self-center max-xl:order-first max-xl:mb-5 sm:max-w-36 xl:mt-3 xl:justify-self-start'
          data-footer-stamp=''
        >
          <PassportOfficeStamp ink='text-atlas-gold' />
        </div>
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
