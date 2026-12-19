import React from 'react';
// Constants
import { VS_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import VsHero from '@/components/vs/VsHero';
import VsListCard from '@/components/vs/VsListCard';
import VsCreateCard from '@/components/vs/VsCreateCard';

// Vs mode (docs/API.md "Vs mode"; signed in): its top across the page, the words in the middle
// and a print either side (19 Dec 2026, the user's wish), then the comparisons you're in and
// starting one, as wide as they were.
function VsPage() {
  const mustVerify = useMustVerifyEmail();
  return (
    <>
      <AppPageHead route={VS_PAGE_URL} />
      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'vs-list-heading', 'aria-describedby': 'vs-page-intro' }}>
        <VsHero headingId='vs-list-heading' linesId='vs-page-intro' />
        <div className='grid w-full max-w-3xl justify-self-center gap-6 pt-4 lg:pt-8' data-vs-content=''>
          <VsListCard />
          <VsCreateCard locked={mustVerify} />
        </div>
      </AppPageShell>
    </>
  );
}

export default VsPage;
