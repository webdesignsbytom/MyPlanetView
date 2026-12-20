import React from 'react';
// Constants
import { ERROR_404_PAGE_URL, HOME_PAGE_URL, FAQ_PAGE_URL, CONTACT_PAGE_URL } from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';
// Data
import { helmetData } from '@/utils/data/helmetData';
import {
  errorPageAdditionalMeta,
  errorPageStructuredData,
} from '@/utils/data/metaData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import AppLink from '@/components/common/AppLink';
import GoldSwash from '@/components/common/GoldSwash';
import GateSign from '@/components/error/GateSign';

/**
 * An address that's no page (19 Dec 2026, the user's wish: the 404 page in the look of the map's
 * "can't be opened" screens, components/map/cantOpen/; it was a paper card with a lost cat):
 * one card, "Error 404" over the heading "Wrong gate" and its gold swash, the words, then an
 * airport's gate sign for gate 404 stamped "No such gate" (GateSign) and the three ways back.
 * The card is navy on the cream paper in light mode, cream on the navy leather in dark mode;
 * the sign stays navy in both. Pre-rendered as dist/404.html (noindex).
 */
function Error404() {
  const pageHelmet = helmetData[ERROR_404_PAGE_URL];

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={[
          ...errorPageAdditionalMeta,
          ...(pageHelmet.additionalMeta || []),
          { name: 'robots', content: 'noindex, nofollow' },
        ]}
        structuredData={errorPageStructuredData}
        canonicalPath={ERROR_404_PAGE_URL}
      />

      <PublicPageLayout layout='middle' mainProps={{ 'aria-labelledby': 'error-404-heading', 'aria-describedby': 'error-404-subtitle' }}>
        <article data-not-found='' className='atlas-card grid w-full max-w-2xl justify-items-center gap-5 justify-self-center px-5 py-8 text-center sm:px-10'>
          <p className='grid items-center gap-3 text-2xs uppercase tracking-wider text-atlas-gold sm:grid-cols-[1.5rem_auto_1.5rem] sm:tracking-xl'>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
            <span>{CompanyName} · Error 404</span>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
          </p>
          <h1 id='error-404-heading' className='text-4xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] sm:text-5xl'>
            Wrong gate
          </h1>
          <GoldSwash className='h-4 w-48 text-atlas-gold sm:w-56' />
          <div className='grid max-w-md gap-2'>
            <p id='error-404-subtitle' className='text-balance italic'>
              This page has gone missing in transit.
            </p>
            <p className='text-balance text-atlas-muted'>The address may be mistyped, or the page has moved on to another destination.</p>
          </div>
          <GateSign />
          <nav aria-label='Ways back' className='grid w-full max-w-md gap-3 sm:grid-cols-2'>
            <AppLink to={HOME_PAGE_URL} label='Back to the home page' className='btn-atlas sm:col-span-2' />
            <AppLink to={FAQ_PAGE_URL} label='Read the FAQ' className='btn-paper' />
            <AppLink to={CONTACT_PAGE_URL} label='Contact us' className='btn-paper' />
          </nav>
        </article>
      </PublicPageLayout>
    </>
  );
}

export default Error404;
