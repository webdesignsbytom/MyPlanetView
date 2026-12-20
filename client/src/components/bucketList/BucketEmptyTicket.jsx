import React from 'react';
// Icons: Feather's, as the rows'
import { FiCalendar, FiCompass, FiMapPin, FiPlus } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import { PrintStub, TickStub } from './BucketRow';

/**
 * The bucket list page's list with nothing on it (19 Dec 2026, the user's wish: "a bit boring
 * when you have nothing in your bucket list. how about a empty ticket"): a row's ticket left
 * blank (.bucket-row, BucketRow's look: navy with a gold edge, cream in dark mode), its tick an
 * empty ring on its punched stub, a dashed print with a compass where a picture goes (on a phone
 * across the top, torn off along a punched perforation, as a row's: PrintStub), "Next adventure"
 * over "Your first adventure goes here", dashed lines where its place and day go, and a "Someday"
 * stamp. For the list's editors (`onAdd`) a line saying what to do and "Create" (20 Dec 2026, the
 * user's wish: "Add the first thing" until then; named "Create your first adventure"), which takes
 * them to the add form's first field; anyone else reads "Nothing on the list yet".
 * data-bucket-empty='all', as the filters' empty words.
 *
 * The stamp and button are a row of their own under the words until xl, the stub's perforation
 * down both rows (20 Dec 2026, the user's report: "doesnt fit properly": beside the words from sm,
 * they squeezed the words to a narrow column and the stamp ran over them); beside them from xl,
 * where the card has the room.
 */
function BucketEmptyTicket({ onAdd = null }) {
  return (
    <div
      className='bucket-row bucket-empty grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-3 gap-y-4 sm:grid-cols-[auto_auto_minmax(0,1fr)] sm:gap-x-4 xl:grid-cols-[auto_auto_minmax(0,1fr)_auto]'
      data-bucket-empty='all'
    >
      <TickStub done={false} className='sm:row-span-2 xl:row-span-1' />
      <PrintStub>
        <span
          aria-hidden='true'
          className='bucket-row-blank grid aspect-[4/1] w-full max-w-[24rem] -rotate-1 place-items-center rounded-sm sm:aspect-[16/10] sm:w-24 sm:max-w-none sm:-rotate-2'
          data-bucket-empty-print=''
        >
          <FiCompass className='size-6' strokeWidth={1.5} />
        </span>
      </PrintStub>
      <div className='grid min-w-0 gap-1.5 py-2' data-bucket-empty-words=''>
        <p aria-hidden='true' className='bucket-empty-kicker text-xs font-bold uppercase tracking-[0.2em]'>
          Next adventure
        </p>
        <p className='text-lg font-bold leading-snug'>{onAdd ? 'Your first adventure goes here' : 'Nothing on the list yet'}</p>
        {onAdd ? <p className='bucket-row-meta text-sm'>Nothing on the list yet. Add something you’d love to do one day and it lands on this ticket.</p> : null}
        {/* Where its place and day will go, left blank */}
        <p aria-hidden='true' className='grid grid-cols-[auto_minmax(0,7rem)_auto_minmax(0,5rem)] items-end justify-start gap-x-2 pt-1' data-bucket-empty-lines=''>
          <FiMapPin className='bucket-row-icon size-4' />
          <span className='bucket-empty-line h-4' />
          <FiCalendar className='bucket-row-icon ml-3 size-4' />
          <span className='bucket-empty-line h-4' />
        </p>
      </div>
      <div
        className={`col-span-full grid grid-flow-col items-center gap-3 sm:col-span-2 sm:col-start-2 sm:gap-5 xl:col-span-1 xl:col-start-auto ${onAdd ? 'justify-between sm:justify-end' : 'justify-end'}`}
        data-bucket-empty-actions=''
      >
        <span aria-hidden='true' className={`grid px-1 py-1.5 ${onAdd ? 'max-[360px]:hidden' : ''}`} data-bucket-empty-stamp=''>
          <span className='bucket-empty-stamp grid rotate-6 rounded-md border-4 border-double px-2 py-1 font-travel text-sm uppercase leading-none tracking-widest sm:px-3 sm:text-lg'>
            Someday
          </span>
        </span>
        {onAdd ? (
          <Button small onClick={onAdd}>
            <FiPlus aria-hidden='true' className='size-4 self-center' strokeWidth={2.5} />
            <span>
              Create<span className='sr-only'> your first adventure</span>
            </span>
          </Button>
        ) : null}
      </div>
    </div>
  );
}

export default BucketEmptyTicket;
