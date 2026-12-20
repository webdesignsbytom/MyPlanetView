import React from 'react';
// Icons
import { FaFlagCheckered } from 'react-icons/fa';
import { FiPlus } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import StubTicket from '@/components/common/StubTicket';
// Utils
import { NO_CHALLENGES } from '@/utils/challenges/challengeWords';

/**
 * "Your challenges" while you're in none (19 Dec 2026, the user's wish: the plain card "needs some
 * better styling to match the sites theme"): a challenge's ticket left blank, as the bucket list's
 * empty ticket is one of its rows: the rows' StubTicket with the chequered flag stamped on its
 * stub, "Next race" over "Your first challenge goes here", a faded "On your marks" stamp where a
 * challenge's status goes, what to do, its fields' labels over dashed blank lines, and "Start a
 * challenge" (`onStart`), which takes you to the start form below. A div, not a list item:
 * there's no list. data-challenge-none.
 */
function ChallengeEmptyTicket({ onStart = null }) {
  return (
    <StubTicket as='div' icon={FaFlagCheckered} number={1} data-challenge-none=''>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-x-4 gap-y-4'>
        <div className='grid gap-1.5'>
          <p aria-hidden='true' className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
            {NO_CHALLENGES.kicker}
          </p>
          <h3 className='text-xl font-bold leading-tight sm:text-2xl'>{NO_CHALLENGES.title}</h3>
        </div>
        {/* Where a challenge's status is stamped, faded: none has started */}
        <span
          aria-hidden='true'
          data-challenge-none-stamp=''
          className='-rotate-6 rounded-md border-2 border-double border-atlas-gold-muted px-2.5 py-1 text-2xs font-bold uppercase tracking-xl text-atlas-gold-muted'
        >
          {NO_CHALLENGES.stamp}
        </span>
        <p className='col-span-2 text-sm'>{NO_CHALLENGES.text}</p>
        {/* Where what it counts, its dates and its target go, left blank */}
        <div aria-hidden='true' data-challenge-none-blanks='' className='col-span-2 grid grid-cols-3 gap-x-6 sm:max-w-md'>
          {NO_CHALLENGES.blanks.map((label) => (
            <span key={label} className='grid gap-2'>
              <span className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{label}</span>
              <span className='h-3 border-b border-dashed border-atlas-gold-muted' />
            </span>
          ))}
        </div>
        {onStart ? (
          <div className='col-span-2 grid justify-items-start pt-2 sm:justify-items-end'>
            <Button small onClick={onStart}>
              <FiPlus aria-hidden='true' className='size-4 self-center' strokeWidth={2.5} />
              <span>{NO_CHALLENGES.start}</span>
            </Button>
          </div>
        ) : null}
      </div>
    </StubTicket>
  );
}

export default ChallengeEmptyTicket;
