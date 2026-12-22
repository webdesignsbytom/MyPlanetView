import React from 'react';
// Icons
import { FaMedal } from 'react-icons/fa';
import { FiPlus } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import StubTicket from '@/components/common/StubTicket';
// Utils
import { NO_VS } from '@/utils/vs/vsWords';

/**
 * "Your comparisons" while you're in none (21 Dec 2026, the user's wish: "this page needs its
 * containers updated as well to match the style"), as the challenges list's empty ticket: a
 * comparison's ticket left blank, the medal stamped on its stub, "Next match" over "Your first
 * comparison goes here", a faded "Head to head" stamp, what to do, its fields' labels over dashed
 * blank lines, and "Start a comparison" (`onStart`), which takes you to the start form below. A
 * div, not a list item: there's no list. data-vs-none.
 */
function VsEmptyTicket({ onStart = null }) {
  return (
    <StubTicket as='div' icon={FaMedal} number={1} data-vs-none=''>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-x-4 gap-y-4'>
        <div className='grid gap-1.5'>
          <p aria-hidden='true' className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
            {NO_VS.kicker}
          </p>
          <h3 className='text-xl font-bold leading-tight sm:text-2xl'>{NO_VS.title}</h3>
        </div>
        {/* Where a comparison would be stamped, faded: none has started */}
        <span
          aria-hidden='true'
          data-vs-none-stamp=''
          className='-rotate-6 rounded-md border-2 border-double border-atlas-gold-muted px-2.5 py-1 text-2xs font-bold uppercase tracking-xl text-atlas-gold-muted'
        >
          {NO_VS.stamp}
        </span>
        <p className='col-span-2 text-sm'>{NO_VS.text}</p>
        {/* Where who's in it, who started it and your map go, left blank */}
        <div aria-hidden='true' data-vs-none-blanks='' className='col-span-2 grid grid-cols-3 gap-x-6 sm:max-w-md'>
          {NO_VS.blanks.map((label) => (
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
              <span>{NO_VS.start}</span>
            </Button>
          </div>
        ) : null}
      </div>
    </StubTicket>
  );
}

export default VsEmptyTicket;
