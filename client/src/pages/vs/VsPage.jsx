import React, { useRef } from 'react';
// Constants
import { VS_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import usePrefersReducedMotion from '@/hooks/usePrefersReducedMotion';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import VsHero from '@/components/vs/VsHero';
import VsListCard from '@/components/vs/VsListCard';
import VsCreateCard from '@/components/vs/VsCreateCard';
import VsBackToMap from '@/components/vs/VsBackToMap';

// Vs mode (docs/API.md "Vs mode"; signed in): its top across the page, the words in the middle
// and a print either side (19 Dec 2026, the user's wish), then the comparisons you're in as
// tickets and starting one on the site's boarding pass, three quarters of the page's width from lg,
// as the challenges page (21 Dec 2026, the user's wish: "this page needs its containers updated as
// well to match the style"), then the banner back to your map (the same day, the user's wish).
function VsPage() {
  const mustVerify = useMustVerifyEmail();
  const reducedMotion = usePrefersReducedMotion();
  const startRef = useRef(null);

  // The empty list's "Start a comparison": down to the start form, focus in its first field (its
  // heading while the email address isn't verified and it has none), as the challenges page's
  const goToStart = () => {
    const card = startRef.current;
    if (!card) return;
    card.scrollIntoView?.({ block: 'start', behavior: reducedMotion ? 'auto' : 'smooth' });
    let target = card.querySelector('input, textarea, select');
    if (!target) {
      target = card.querySelector('h2');
      target?.setAttribute('tabindex', '-1');
    }
    target?.focus({ preventScroll: true });
  };

  return (
    <>
      <AppPageHead route={VS_PAGE_URL} />
      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'vs-list-heading', 'aria-describedby': 'vs-page-intro' }}>
        <VsHero headingId='vs-list-heading' linesId='vs-page-intro' />
        <div className={`grid gap-12 pt-4 lg:pt-8 ${UNDER_HERO_WIDTH}`} data-vs-content=''>
          <VsListCard onStart={goToStart} />
          <div ref={startRef} className='grid'>
            <VsCreateCard locked={mustVerify} />
          </div>
          <VsBackToMap />
        </div>
      </AppPageShell>
    </>
  );
}

export default VsPage;
