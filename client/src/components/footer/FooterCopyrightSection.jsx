import React from 'react';
// Constants
import { CompanyName, DEVELOPER_NAME, DEVELOPER_URL } from '@/utils/constants/constants';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import { useAtlasLook } from '@/components/site/siteLook';
import NewTabHint from '@/components/common/NewTabHint';
import useFooterYear from './useFooterYear';

function FooterCopyrightSection() {
  const year = useFooterYear();
  const atlas = useAtlasLook();

  const lines = (
    <>
      <p>
        © {year} {CompanyName}
      </p>
      <p>
        Website by{' '}
        <AppAnchor
          href={DEVELOPER_URL}
          target='_blank'
          rel='noopener noreferrer nofollow'
          className='underline hover:text-poster-red-deep'
        >
          {DEVELOPER_NAME}
          <NewTabHint />
        </AppAnchor>
      </p>
    </>
  );

  // The atlas look's line runs only as wide as the columns above it
  if (atlas) {
    return (
      <div className='grid w-full max-w-6xl px-6 sm:px-8'>
        <section className='grid gap-2 border-t border-atlas-gold-muted/40 py-4 text-center text-sm text-atlas-cream/80 sm:grid-cols-rev sm:text-left'>
          {lines}
        </section>
      </div>
    );
  }

  return (
    <section className='grid w-full gap-2 border-t-2 border-dashed border-poster-brown px-6 py-4 text-center text-sm sm:grid-cols-rev sm:px-8 sm:text-left'>
      {lines}
    </section>
  );
}

export default FooterCopyrightSection;
