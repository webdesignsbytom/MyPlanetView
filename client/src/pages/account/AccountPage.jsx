import React from 'react';
// Constants
import { ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import AppPageShell from '@/components/common/AppPageShell';
import AccountPageHeader from '@/components/account/AccountPageHeader';
import AccountPageMainContainer from '@/components/account/AccountPageMainContainer';
import AccountSectionNav from '@/components/account/AccountSectionNav';
// Hooks
import useAccountSection from '@/hooks/useAccountSection';

// All the page's width but 2rem a side from lg to xl, as every page's content (common/PrintsHero
// UNDER_HERO_WIDTH; 25 Dec 2026, the user: "all the other pages need to match these width changes to the main content on the home page"), then three quarters
const ACCOUNT_WIDTH = 'w-full justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4';

/**
 * The account page (19 Dec 2026, the user's wish: "a full redesign to match the cool styles we have
 * been doing elsewhere. but we dont want to go over the top cos its more of a data page"): its top
 * on the page's paper, then from lg an index down the side (AccountSectionNav, staying in view)
 * beside the cards, grouped as utils/account/accountSections.js lists them; below lg the top, a
 * "Go to" dropdown and the cards. As wide as the bucket list's and the FAQ's (20 Dec 2026, the
 * user's wish: it was "a little less wide"): the 104rem frame, the index and cards three quarters
 * of it from xl (24 Dec 2026, the user's wish: from lg the cards beside the index were far too
 * thin on a 1024–1279px screen), the whole of it below.
 */
function AccountPage() {
  const pageHelmet = helmetData[ACCOUNT_PAGE_URL];
  const current = useAccountSection();

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={pageHelmet.additionalMeta}
        structuredData={pageHelmet.structuredData}
        canonicalPath={ACCOUNT_PAGE_URL}
      />

      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'account-title', 'aria-describedby': 'account-subtitle' }}>
        <div className={`grid min-w-0 gap-6 lg:grid-cols-[16rem_minmax(0,1fr)] lg:gap-x-10 lg:gap-y-8 ${ACCOUNT_WIDTH}`} data-account-layout=''>
          <AccountPageHeader className='lg:col-start-2' />
          {/* Down the side from lg, beside the top and the cards */}
          <div className='grid min-w-0 content-start lg:col-start-1 lg:row-span-2 lg:row-start-1'>
            <AccountSectionNav current={current} />
          </div>
          <div className='grid min-w-0 lg:col-start-2'>
            <AccountPageMainContainer />
          </div>
        </div>
      </AppPageShell>
    </>
  );
}

export default AccountPage;
