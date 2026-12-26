import React from 'react';
// Icons
import { FaFlagCheckered } from 'react-icons/fa';
// Components
import Medal from '@/components/common/Medal';
// Styles
import '@/styles/stubTicket.css';
// Utils
import { countParts, ordinal, podiumMedal } from '@/utils/challenges/challengeWords';
import { isProofMeasure } from '@/utils/challenges/challengeRules';

// A punched notch at each end of the stub's perforation, showing the card's own colour
const NOTCH = 'stub-ticket-notch absolute -right-2.5 size-5 rounded-full';

/**
 * The stub: the place, behind a dashed perforation (19 Dec 2026, the user's wish: "a slightly
 * different one for 1st, 2nd and 3rd", in the site's ticket style). The podium's is its medal in
 * gold, silver or bronze with the place under it, as a ticket's number; everyone else's the place
 * as a round rubber stamp, as the challenge list's tickets have.
 */
function Stub({ rank, medal }) {
  return (
    <span className='stub-ticket-stub relative grid content-center justify-items-center gap-1.5 border-r-2 border-dashed px-2 py-3'>
      {medal ? (
        <span className='grid justify-items-center gap-1.5' data-leaderboard-medal={medal}>
          <Medal tier={medal} className='h-10 w-10' />
          <span className='text-2xs font-bold uppercase leading-none tracking-xl text-atlas-gold'>{ordinal(rank)}</span>
        </span>
      ) : (
        <span className='grid size-12 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold-muted text-2xs font-bold uppercase tracking-wider text-atlas-gold'>
          {ordinal(rank)}
        </span>
      )}
      <span aria-hidden='true' className={`${NOTCH} -top-2.5`} />
      <span aria-hidden='true' className={`${NOTCH} -bottom-2.5`} />
    </span>
  );
}

// A challenge's leaderboard (docs/API.md, "Friends challenges"): names and counts only,
// never a map or a place. Each a slim ticket (styles/stubTicket.css). With a target,
// those who reached it come first (the first there leads) with a chequered flag; equal places
// share a rank and its medal, and nought earns none (once settled, the server's medals). "You" is
// marked by a brighter gold edge, and someone whose map no longer counts says so. Since 20 Dec
// 2026 (docs/history/HISTORY.md job 23): each person's gain since you last looked ("+2"), how much of a
// score counted from the map has a photo ("9 with a photo"), and distance in `unit`.
function ChallengeLeaderboard({ challenge, measure = challenge?.measure, members, unit = 'km' }) {
  const settled = Boolean(challenge?.settled);
  const showProved = challenge && !isProofMeasure(measure);
  return (
    <ol className='grid gap-3' aria-label='Leaderboard'>
      {members.map((member, index) => {
        const medal = podiumMedal(member, { settled });
        const { number, words } = countParts(challenge ?? measure, member.count, { unit });
        return (
          <li
            key={`${member.name}-${index}`}
            {...(member.isYou ? { 'data-you': '' } : {})}
            data-leaderboard-row={medal ?? 'rest'}
            className={`stub-ticket stub-ticket-slim relative grid grid-cols-[4.5rem_minmax(0,1fr)] overflow-hidden sm:grid-cols-[5.5rem_minmax(0,1fr)] ${member.isYou ? 'stub-ticket-you' : ''}`}
          >
            <Stub rank={member.rank} medal={medal} />
            <span className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-4 py-3 sm:px-5'>
              <span className='grid min-w-0'>
                {/* Wrapped, never cut short: "(you)" fell off on a phone (19 Dec 2026) */}
                <span className='break-words font-semibold'>
                  {member.name}
                  {member.isYou ? ' (you)' : ''}
                </span>
                <span className='text-xs opacity-80'>
                  {[
                    member.startedIt ? 'Started it' : null,
                    member.counting ? null : 'No map counting',
                    showProved && member.counting && member.count > 0 && typeof member.provedCount === 'number'
                      ? member.provedCount >= member.count
                        ? 'All with a photo'
                        : `${countParts(challenge, member.provedCount, { unit }).number} with a photo`
                      : null,
                  ]
                    .filter(Boolean)
                    .join(' · ')}
                </span>
              </span>
              {/* As a boarding pass's field: the number over its words in spaced capitals; the
                  space keeps "2 countries" one phrase when read */}
              <span className='grid grid-flow-col items-center gap-2' data-leaderboard-count=''>
                {member.reachedTarget ? (
                  <>
                    <FaFlagCheckered aria-hidden='true' className='text-lg text-atlas-gold' />
                    <span className='sr-only'>Reached the target:</span>
                  </>
                ) : null}
                {member.gain ? (
                  <span className='rounded-full bg-atlas-gold/20 px-2 py-0.5 text-xs font-bold text-atlas-gold' data-leaderboard-gain=''>
                    +{countParts(challenge ?? measure, member.gain, { unit }).number}
                    <span className='sr-only'> since you last looked</span>
                  </span>
                ) : null}
                <span className='grid justify-items-end text-right'>
                  <span className='text-2xl font-bold leading-none'>{number}</span>{' '}
                  {words ? <span className='text-2xs uppercase leading-tight tracking-wider text-atlas-gold'>{words}</span> : null}
                </span>
              </span>
            </span>
          </li>
        );
      })}
    </ol>
  );
}

export default ChallengeLeaderboard;
