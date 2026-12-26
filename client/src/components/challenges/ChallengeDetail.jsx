import React, { Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaTrophy, FaPlus } from 'react-icons/fa';
// Api
import { markChallengeSeen } from '@/api/challengesApi';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useChallenge from '@/hooks/useChallenge';
import { challengesChanged } from '@/hooks/useMyChallenges';
import useViewerDistanceUnit from '@/hooks/useViewerDistanceUnit';
// Constants
import { CHALLENGES_PAGE_URL } from '@/utils/constants/routes';
// Components
import PaperCard from '@/components/common/PaperCard';
import ListLoading from '@/components/common/ListLoading';
import Button from '@/components/common/Button';
import Medal from '@/components/common/Medal';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import { ShareCardDialog } from '@/components/map/lazyMapPanels';
import ChallengesHero from './ChallengesHero';
import ChallengeLeaderboard from './ChallengeLeaderboard';
import ChallengeInviteCard from './ChallengeInviteCard';
import ChallengeMyMapCard from './ChallengeMyMapCard';
import ChallengeSettingsCard from './ChallengeSettingsCard';
import ChallengeNews from './ChallengeNews';
import ChallengeThings from './ChallengeThings';
import ChallengeProofs from './ChallengeProofs';
import ChallengeUnproved from './ChallengeUnproved';
import ChallengeProofDialog from './ChallengeProofDialog';
import ChallengeWonDialog from './ChallengeWonDialog';
// Utils
import { STATUS_WORDS, challengeName, dateRange, measureDescription, measureLabel, resultWords, targetWords } from '@/utils/challenges/challengeWords';
import { isProofMeasure } from '@/utils/challenges/challengeRules';
import { challengeCardOptions } from '@/utils/shareCard/cardOptions';
import { useAuth } from '@/auth/AuthContext';
import { firstName } from '@/utils/sharing/shareLinks';
import { formatDay } from '@/utils/functions/dates';

// What you've seen is noted ("since you last looked" starts again), and the list asked for again,
// so its marks and the site bar's dot go
const markSeen = (id) =>
  markChallengeSeen(id)
    .then(() => challengesChanged())
    .catch(() => {});

// What a challenge counts and when, under its title
const introOf = (challenge, unit) => {
  const target = targetWords(challenge, { unit });
  return `${measureLabel(challenge)}, ${dateRange(challenge).replace(/^All time$/, 'all time')}${target ? `. ${target}.` : '.'}`;
};

// One challenge's page: what it counts and when, a finished one's result, the leaderboard with what
// changed since you last looked and what of yours still has no photo, a list's things or the
// results people add with their photos, the link to invite friends, the map that counts for you,
// and for the starter the changes, finishing an all-time one and deleting it. Anyone not in it is
// told it doesn't exist (the server's 404).
// Drawn at once, never a page of spinner (19 Dec 2026, the user's wish: "why does a page need a
// loading spinner at all. they should just load and then wait for the stuff to populate"): its
// top from what's known (useChallenge: a copy kept from this visit, else its line in your kept
// challenges list), the leaderboard with its own loading stamp until the challenge is in, then
// its other cards. With nothing known (a link opened straight away), the top says it's opening.
// Once the server's answer is in, what changed since you last looked has been shown, so it's
// marked seen (docs/history/HISTORY.md job 23); a medal not yet seen opens its celebration first.
function ChallengeDetail({ challengeId }) {
  const mustVerify = useMustVerifyEmail();
  const unit = useViewerDistanceUnit();
  const { challenge, summary, error, replace, fresh } = useChallenge(challengeId);
  const [proofFor, setProofFor] = useState(null);
  const [celebrating, setCelebrating] = useState(false);
  const [sharing, setSharing] = useState(false);
  const seenRef = useRef(null);
  const celebratedRef = useRef(null);
  // The ticket designs' "Awarded to" line: your first name, as the site signs your invites
  const { user } = useAuth();
  const person = firstName(user?.name) || null;
  const card = useMemo(() => (challenge?.result ? challengeCardOptions(challenge, { unit, person }) : null), [challenge, unit, person]);

  useEffect(() => {
    if (!fresh || !challenge) return;
    // A medal not yet seen, on opening or as the starter finishes it: its celebration, which marks
    // it seen as it closes
    const unseenMedal = Boolean(challenge.result?.medal) && !challenge.result.seen;
    if (unseenMedal && celebratedRef.current !== challenge.id) {
      celebratedRef.current = challenge.id;
      seenRef.current = challenge.id;
      setCelebrating(true);
      return;
    }
    if (seenRef.current === challenge.id) return;
    seenRef.current = challenge.id;
    if (!unseenMedal) markSeen(challenge.id);
  }, [fresh, challenge]);

  if (error) {
    return (
      // The page's only heading here, so its h1 (the header's, when the challenge opens)
      <PaperCard strip title='Challenge' titleId='challenge-page-heading' headingLevel={1} className={UNDER_HERO_WIDTH}>
        <p role='alert' className='text-sm'>
          {error}
        </p>
        <Link to={CHALLENGES_PAGE_URL} className='text-sm font-medium underline underline-offset-4'>
          Your challenges
        </Link>
      </PaperCard>
    );
  }

  const proofMeasure = challenge && isProofMeasure(challenge.measure);
  const canAdd = Boolean(challenge && proofMeasure && !mustVerify && challenge.myMap && ['RUNNING', 'FINAL_COUNT'].includes(challenge.status));
  const saved = (updated) => {
    setProofFor(null);
    replace(updated);
    challengesChanged();
  };

  return (
    <>
      {/* The challenges page's top (19 Dec 2026, the user's wish: "same with the actual page"):
          its status, its title, what it counts and when */}
      <ChallengesHero
        headingId='challenge-page-heading'
        kicker={summary ? STATUS_WORDS[summary.status] : 'Friends challenge'}
        title={summary ? challengeName(summary.title) : 'Opening the challenge…'}
        titleSize='medium'
        intro={summary ? introOf(summary, unit) : null}
        introId='challenge-page-intro'
      />
      <div className={`grid gap-10 pt-4 lg:pt-8 ${UNDER_HERO_WIDTH}`} data-challenge-content=''>
        {challenge?.settled && challenge.result ? (
          <PaperCard strip title='The result' titleId='challenge-result-heading' data-challenge-result={challenge.result.medal ?? 'none'}>
            <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4'>
              {challenge.result.medal ? <Medal tier={challenge.result.medal.toLowerCase()} className='size-14' /> : <FaTrophy aria-hidden='true' className='size-10 text-atlas-gold-muted' />}
              <div className='grid gap-1'>
                <p className='text-2xl font-bold'>{resultWords(challenge.result)}</p>
                <p className='text-sm opacity-80'>The results are fixed. {challenge.result.medal === 'GOLD' ? 'Your map earned a badge for the win.' : ''}</p>
              </div>
            </div>
            {card ? (
              <div className='grid justify-items-start'>
                <Button small onClick={() => setSharing(true)}>
                  Share your medal
                </Button>
              </div>
            ) : null}
          </PaperCard>
        ) : null}
        <PaperCard strip title='Leaderboard' titleId='challenge-board-heading'>
          {summary ? <p className='text-sm opacity-80'>{measureDescription(summary)}</p> : null}
          {challenge?.status === 'FINAL_COUNT' && challenge.finalResultsOn ? (
            <p className='text-sm' data-challenge-final-count=''>
              The last day has gone: photos of it still count until the results are final on {formatDay(challenge.finalResultsOn)}.
            </p>
          ) : null}
          {challenge ? <ChallengeNews challenge={challenge} unit={unit} /> : null}
          {challenge ? (
            <ChallengeLeaderboard challenge={challenge} members={challenge.members} unit={unit} />
          ) : (
            <ListLoading icon={<FaTrophy />} words='Loading the leaderboard…' data-list-loading='leaderboard' />
          )}
          {challenge && !challenge.settled ? <ChallengeUnproved challenge={challenge} /> : null}
        </PaperCard>
        {challenge?.measure === 'CHECKLIST' ? (
          <PaperCard strip title='Things to do' titleId='challenge-things-heading'>
            <p className='text-sm opacity-80'>Tick each one off with a photo from your map that shows it. Everyone in it sees the photo, never where it was taken.</p>
            <ChallengeThings challenge={challenge} canTick={canAdd} onTick={(thing) => setProofFor({ thing })} />
          </PaperCard>
        ) : null}
        {proofMeasure ? (
          <PaperCard
            strip
            title={challenge.measure === 'OWN_RESULTS' ? `Results: ${challenge.resultName ?? 'what’s counted'}` : 'Photos added'}
            titleId='challenge-proofs-heading'
            data-challenge-proofs-card=''
          >
            {challenge.measure === 'OWN_RESULTS' && canAdd ? (
              <div className='grid justify-items-start'>
                <Button small onClick={() => setProofFor({ thing: null })}>
                  <FaPlus aria-hidden='true' />
                  <span>Add a result</span>
                </Button>
              </div>
            ) : null}
            <ChallengeProofs challenge={challenge} onChanged={saved} />
          </PaperCard>
        ) : null}
        {challenge ? (
          <>
            {['UPCOMING', 'RUNNING'].includes(challenge.status) ? (
              <ChallengeInviteCard challenge={challenge} canReset={challenge.youStartedIt && !mustVerify} onChanged={replace} />
            ) : null}
            {challenge.settled ? null : <ChallengeMyMapCard challenge={challenge} locked={mustVerify} onChanged={replace} />}
            {challenge.youStartedIt && !mustVerify && !challenge.settled ? <ChallengeSettingsCard challenge={challenge} onChanged={replace} /> : null}
          </>
        ) : null}
      </div>
      {proofFor && challenge?.myMap ? (
        <ChallengeProofDialog challenge={challenge} thing={proofFor.thing} mapId={challenge.myMap.id} onSaved={saved} onClose={() => setProofFor(null)} />
      ) : null}
      {celebrating && challenge?.result?.medal ? (
        <ChallengeWonDialog
          challenge={challenge}
          unit={unit}
          onShare={() => {
            setCelebrating(false);
            setSharing(true);
            markSeen(challenge.id);
          }}
          onClose={() => {
            setCelebrating(false);
            markSeen(challenge.id);
          }}
        />
      ) : null}
      {sharing && card ? (
        <Suspense fallback={null}>
          <ShareCardDialog card={card} title={card.dialogTitle} onClose={() => setSharing(false)} />
        </Suspense>
      ) : null}
    </>
  );
}

export default ChallengeDetail;
