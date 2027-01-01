import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaFlagCheckered } from 'react-icons/fa';
import useViewerDistanceUnit from '@/hooks/useViewerDistanceUnit';
import { FiChevronRight } from 'react-icons/fi';
// Hooks
import useMyChallenges from '@/hooks/useMyChallenges';
import { preloadChallenge } from '@/hooks/useChallenge';
// Constants
import { challengePath } from '@/utils/constants/routes';
// Components
import Button from '@/components/common/Button';
import ListLoading from '@/components/common/ListLoading';
import StubTicket from '@/components/common/StubTicket';
import Medal from '@/components/common/Medal';
import ChallengeEmptyTicket from './ChallengeEmptyTicket';
// Utils
import { STATUS_WORDS, challengeName, countWords, dateRange, listNewsWords, measureLabel, ordinal, targetWords } from '@/utils/challenges/challengeWords';

// How many tickets show at first, and how many more each "Show more challenges" adds (1 Jan 2027,
// the user's wish: the whole list made the page too long)
export const CHALLENGES_PER_PAGE = 5;

// A challenge's status as a rubber stamp, tilted, in the card's gold (darker on dark mode's cream):
// filled faintly while it's on, plain before it starts, faded once it's over
const STATUS_LOOK = {
  RUNNING: 'border-atlas-gold bg-atlas-gold/15 text-atlas-gold',
  FINAL_COUNT: 'border-atlas-gold bg-atlas-gold/15 text-atlas-gold',
  UPCOMING: 'border-atlas-gold-muted text-atlas-gold',
  ENDED: 'border-atlas-gold-muted text-atlas-gold-muted',
};

// What it counts, its dates and its target, as a boarding pass's fields: a small gold label over
// each value
function ChallengeFields({ challenge, unit }) {
  const target = targetWords(challenge, { unit });
  const fields = [
    { key: 'counts', label: 'Counts', value: measureLabel(challenge) },
    { key: 'dates', label: challenge.allTime ? 'When' : 'Dates', value: dateRange(challenge) },
    ...(target ? [{ key: 'target', label: 'Target', value: target }] : []),
  ];
  return (
    <dl className='grid grid-cols-2 gap-x-6 gap-y-3 lg:grid-flow-col lg:auto-cols-max lg:grid-cols-none lg:gap-x-10'>
      {fields.map(({ key, label, value }) => (
        <div key={key} data-challenge-field={key} className={`grid content-start gap-0.5 ${key === 'dates' ? 'col-span-2 sm:col-span-1' : ''}`}>
          <dt className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{label}</dt>
          <dd className='text-sm font-semibold'>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

// A finished challenge's medal (24 Dec 2026, the user's wish: under the status stamp it made the
// ticket too tall): on a phone in the middle of the stub's strip, before the barcode (`where`
// 'stub', hidden from sm by the stub); from sm right after the title (`where` 'title'), no taller
// than the title's line, so the ticket is as tall as one with no medal
function ChallengeMedal({ medal, where }) {
  const onTitle = where === 'title';
  return (
    <span data-challenge-medal={medal} data-medal-place={where} className={onTitle ? 'hidden sm:grid' : 'grid'}>
      <Medal tier={medal.toLowerCase()} className={onTitle ? 'size-7.5' : 'size-10'} />
    </span>
  );
}

// The challenges you're in, newest joined first (19 Dec 2026, the user's wish: the page redesigned
// in About's and the bucket list's look; then "give this a bit of a improvement as well in our cool
// style for tickets"): the heading on the page's ground, then each challenge a ticket
// (common/StubTicket: its stub the chequered flag stamped, its number and a barcode), its title (a
// link to its page, the whole ticket pressing it; its first letter a capital, challengeName) with
// its status stamped beside it, what it counts, its dates and target as a boarding pass's fields,
// and your count and how many are in. The ranks are on each challenge's page. Shown at once from
// the visit's copy (fetched in the background once signed in), and checked again quietly; its
// loading stamp only when there's no copy yet. In none, a blank ticket (ChallengeEmptyTicket),
// whose button (`onStart`) goes to the start form.
// Since 20 Dec 2026 (docs/history/HISTORY.md job 23): what changed since you last looked ("You’re up to 2nd",
// "New results"), your place, and a finished one's medal; distance in your own unit.
// Since 1 Jan 2027: the first five, then "Show more challenges" (the site's navy button) adds five
// more each press, the keyboard's focus going to the first new one.
function ChallengeListCard({ onStart = null }) {
  const { challenges, error } = useMyChallenges();
  const unit = useViewerDistanceUnit();
  const [shown, setShown] = useState(CHALLENGES_PER_PAGE);
  const listRef = useRef(null);
  // The first ticket a press of "Show more" brought in, to put the focus on once it's drawn
  const focusFrom = useRef(null);
  useEffect(() => {
    if (focusFrom.current === null) return;
    listRef.current?.querySelectorAll('li h3 a')[focusFrom.current]?.focus();
    focusFrom.current = null;
  }, [shown]);
  const showMore = () => {
    focusFrom.current = shown;
    setShown((count) => count + CHALLENGES_PER_PAGE);
  };
  const more = challenges ? challenges.length - shown : 0;
  return (
    <section aria-labelledby='your-challenges-heading' data-challenge-list='' className='grid content-start gap-4 text-ground-ink'>
      <h2 id='your-challenges-heading' className='ground-inset text-3xl font-bold leading-tight text-ground-title sm:text-4xl'>
        Your challenges
      </h2>
      {challenges === null ? (
        // The loading stamp, the flag in its turning ring, never a plain spinner (19 Dec 2026)
        <ListLoading icon={<FaFlagCheckered />} words='Loading your challenges…' data-list-loading='challenges' />
      ) : error ? (
        <p role='alert' className='atlas-card px-6 py-5 text-sm'>
          {error}
        </p>
      ) : challenges.length === 0 ? (
        <ChallengeEmptyTicket onStart={onStart} />
      ) : (
        <ul ref={listRef} className='grid gap-4'>
          {challenges.slice(0, shown).map((challenge, index) => (
            <StubTicket
              key={challenge.id}
              icon={FaFlagCheckered}
              number={index + 1}
              mark={challenge.medal ? <ChallengeMedal medal={challenge.medal} where='stub' /> : null}
              data-challenge-row={challenge.status}
              className='stub-ticket-link'
            >
              <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-x-4 gap-y-4'>
                <span className='grid grid-cols-[minmax(0,auto)_auto] items-center justify-start gap-3'>
                  <h3 className='break-words text-xl font-bold leading-tight sm:text-2xl'>
                    {/* The whole ticket opens it: the link's press area stretched over the ticket.
                        Pointed at or focused, its challenge starts loading, so its page usually
                        opens whole (19 Dec 2026) */}
                    <Link
                      to={challengePath(challenge.id)}
                      onPointerEnter={() => preloadChallenge(challenge.id)}
                      onFocus={() => preloadChallenge(challenge.id)}
                      className='text-atlas-title underline-offset-4 after:absolute after:inset-0 after:rounded-[16px] hover:underline'
                    >
                      {challengeName(challenge.title)}
                    </Link>
                  </h3>
                  {challenge.medal ? <ChallengeMedal medal={challenge.medal} where='title' /> : null}
                </span>
                <span className='grid justify-items-end gap-2'>
                <span
                  data-challenge-status={challenge.status}
                  className={`-rotate-6 rounded-md border-2 border-double px-2.5 py-1 text-2xs font-bold uppercase tracking-xl ${STATUS_LOOK[challenge.status] || STATUS_LOOK.ENDED}`}
                >
                  {STATUS_WORDS[challenge.status]}
                </span>
                {challenge.news ? (
                  <span className='rounded-full bg-atlas-gold px-2.5 py-0.5 text-2xs font-bold uppercase tracking-wider text-atlas-night' data-challenge-news-mark=''>
                    {listNewsWords(challenge.news)}
                  </span>
                ) : null}
                </span>
                <div className='col-span-2'>
                  <ChallengeFields challenge={challenge} unit={unit} />
                </div>
                <p className='col-span-2 grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 border-t border-dashed border-atlas-gold-muted pt-3 text-sm text-atlas-gold'>
                  <span>
                    You: {challenge.counting ? countWords(challenge, challenge.myCount, { unit }) : 'no map counting'}
                    {challenge.reachedTarget ? ' (target reached)' : ''} ·{' '}
                    {challenge.memberCount === 1
                      ? 'just you so far'
                      : challenge.myRank && challenge.counting
                        ? `${ordinal(challenge.myRank)} of ${challenge.memberCount}`
                        : `${challenge.memberCount} people`}
                  </span>
                  <FiChevronRight aria-hidden='true' className='size-5' />
                </p>
              </div>
            </StubTicket>
          ))}
        </ul>
      )}
      {more > 0 ? (
        <Button quiet onClick={showMore} className='justify-self-center'>
          Show more challenges
        </Button>
      ) : null}
    </section>
  );
}

export default ChallengeListCard;
