import React, { useRef } from 'react';
// Constants
import { CHALLENGES_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import usePrefersReducedMotion from '@/hooks/usePrefersReducedMotion';
// Utils
import { CHALLENGES_PAGE } from '@/utils/challenges/challengeWords';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import ChallengesHero from '@/components/challenges/ChallengesHero';
import ChallengeListCard from '@/components/challenges/ChallengeListCard';
import ChallengeCreateCard from '@/components/challenges/ChallengeCreateCard';
import VsModeCard from '@/components/challenges/VsModeCard';
import ChallengesPhotoBand from '@/components/challenges/ChallengesPhotoBand';
import ChallengeQuestions from '@/components/challenges/ChallengeQuestions';

// Friends challenges (docs/API.md, "Friends challenges"; signed in), redesigned on 19 Dec 2026
// (the user's wish: "a header like about, a form like the bucket list", Vs mode with its own
// stamp and button): About's top across the page, then, three quarters of its width from lg,
// the ones you're in, starting one on the boarding pass, Vs mode, two photos with their stamps as
// About's top has them (21 Dec 2026, the user's wish), and "How challenges work" (20 Dec 2026, the
// user's wish: "a faq on how they works and how to use them").
function ChallengesPage() {
  const mustVerify = useMustVerifyEmail();
  const reducedMotion = usePrefersReducedMotion();
  const startRef = useRef(null);

  // The empty list's "Start a challenge": down to the start form, focus in its first field (its
  // heading while the email address isn't verified and it has none), as the bucket list's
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
      <AppPageHead route={CHALLENGES_PAGE_URL} />
      <AppPageShell width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'challenges-page-heading', 'aria-describedby': 'challenges-page-intro' }}>
        <ChallengesHero
          headingId='challenges-page-heading'
          kicker={CHALLENGES_PAGE.kicker}
          title={CHALLENGES_PAGE.title}
          titleSize='wide'
          tagline={CHALLENGES_PAGE.tagline}
          intro={CHALLENGES_PAGE.intro}
          introId='challenges-page-intro'
        />
        <div className={`grid gap-12 pt-4 lg:pt-8 ${UNDER_HERO_WIDTH}`} data-challenges-content=''>
          <ChallengeListCard onStart={goToStart} />
          <div ref={startRef} className='grid'>
            <ChallengeCreateCard locked={mustVerify} />
          </div>
          <VsModeCard />
          <ChallengesPhotoBand />
          <ChallengeQuestions />
        </div>
      </AppPageShell>
    </>
  );
}

export default ChallengesPage;
