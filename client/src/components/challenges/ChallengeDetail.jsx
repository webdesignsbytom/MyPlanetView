import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaTrophy } from 'react-icons/fa';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useChallenge from '@/hooks/useChallenge';
// Constants
import { CHALLENGES_PAGE_URL } from '@/utils/constants/routes';
// Components
import PaperCard from '@/components/common/PaperCard';
import ListLoading from '@/components/common/ListLoading';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import ChallengesHero from './ChallengesHero';
import ChallengeLeaderboard from './ChallengeLeaderboard';
import ChallengeInviteCard from './ChallengeInviteCard';
import ChallengeMyMapCard from './ChallengeMyMapCard';
import ChallengeSettingsCard from './ChallengeSettingsCard';
// Utils
import { CHALLENGE_MEASURES, STATUS_WORDS, challengeName, dateRange, measureLabel } from '@/utils/challenges/challengeWords';

// What a challenge counts and when, under its title
const introOf = (challenge) => `${measureLabel(challenge.measure)}, ${dateRange(challenge)}${challenge.target ? `. First to ${challenge.target}.` : '.'}`;

// One challenge's page: what it counts and when, the leaderboard, the link to invite
// friends, the map that counts for you, and for the starter the changes and deleting it.
// Anyone not in it is told it doesn't exist (the server's 404).
// Drawn at once, never a page of spinner (19 Dec 2026, the user's wish: "why does a page need a
// loading spinner at all. they should just load and then wait for the stuff to populate"): its
// top from what's known (useChallenge: a copy kept from this visit, else its line in your kept
// challenges list), the leaderboard with its own loading stamp until the challenge is in, then
// its other cards. With nothing known (a link opened straight away), the top says it's opening.
function ChallengeDetail({ challengeId }) {
  const mustVerify = useMustVerifyEmail();
  const { challenge, summary, error, replace } = useChallenge(challengeId);

  if (error) {
    return (
      // The page's only heading here, so its h1 (the header's, when the challenge opens)
      <PaperCard title='Challenge' titleId='challenge-page-heading' headingLevel={1} className={UNDER_HERO_WIDTH}>
        <p role='alert' className='text-sm'>
          {error}
        </p>
        <Link to={CHALLENGES_PAGE_URL} className='text-sm font-medium underline underline-offset-4'>
          Your challenges
        </Link>
      </PaperCard>
    );
  }

  return (
    <>
      {/* The challenges page's top (19 Dec 2026, the user's wish: "same with the actual page"):
          its status, its title, what it counts and when */}
      <ChallengesHero
        headingId='challenge-page-heading'
        kicker={summary ? STATUS_WORDS[summary.status] : 'Friends challenge'}
        title={summary ? challengeName(summary.title) : 'Opening the challenge…'}
        titleSize='medium'
        intro={summary ? introOf(summary) : null}
        introId='challenge-page-intro'
      />
      <div className={`grid gap-10 pt-4 lg:pt-8 ${UNDER_HERO_WIDTH}`} data-challenge-content=''>
        <PaperCard title='Leaderboard' titleId='challenge-board-heading'>
          {summary ? <p className='text-sm opacity-80'>{CHALLENGE_MEASURES[summary.measure]?.description}</p> : null}
          {challenge ? (
            <ChallengeLeaderboard measure={challenge.measure} members={challenge.members} />
          ) : (
            <ListLoading icon={<FaTrophy />} words='Loading the leaderboard…' data-list-loading='leaderboard' />
          )}
        </PaperCard>
        {challenge ? (
          <>
            {challenge.status === 'ENDED' ? null : (
              <ChallengeInviteCard challenge={challenge} canReset={challenge.youStartedIt && !mustVerify} onChanged={replace} />
            )}
            <ChallengeMyMapCard challenge={challenge} locked={mustVerify} onChanged={replace} />
            {challenge.youStartedIt && !mustVerify ? <ChallengeSettingsCard challenge={challenge} onChanged={replace} /> : null}
          </>
        ) : null}
      </div>
    </>
  );
}

export default ChallengeDetail;
