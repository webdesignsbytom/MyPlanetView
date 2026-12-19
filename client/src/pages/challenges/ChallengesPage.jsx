import React from 'react';
// Constants
import { CHALLENGES_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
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

// Friends challenges (docs/API.md, "Friends challenges"; signed in), redesigned on 19 Dec 2026
// (the user's wish: "a header like about, a form like the bucket list", Vs mode with its own
// stamp and button): About's top across the page, then, three quarters of its width from lg,
// the ones you're in, starting one on the boarding pass, and Vs mode.
function ChallengesPage() {
  const mustVerify = useMustVerifyEmail();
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
          <ChallengeListCard />
          <ChallengeCreateCard locked={mustVerify} />
          <VsModeCard />
        </div>
      </AppPageShell>
    </>
  );
}

export default ChallengesPage;
