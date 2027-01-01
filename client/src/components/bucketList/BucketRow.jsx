import React, { useState } from 'react';
// Icons: Feather's thin outline set, crisp at small sizes (16 Dec 2026, the user's report: Font
// Awesome's solid shapes looked blurry at 12 to 13 pixels)
import { FiCalendar, FiCheck, FiEdit2, FiGlobe, FiMapPin } from 'react-icons/fi';
import { FaTrashAlt } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import PlaneArrow from '@/components/common/PlaneArrow';
import MapIconButton from '@/components/map/MapIconButton';
// Utils
import { posterUrl } from '@/utils/map/posterData';
import { rowDay, rowPictures, rowPlace } from '@/utils/bucketList/bucketRows';

/**
 * One thing on the bucket list page's list (16 Dec 2026, the user's design): a navy card with a
 * gold edge on the ivory page, as the numbers card, a gold edge down its left once done; its tick
 * (a gold disc with a tick, else an empty ring, which the map's editors press to tick it off:
 * `onTick`, since 20 Dec 2026), its picture (rowPictures: the tick's photo,
 * then its place's poster, the next tried when one won't load, else a globe), its name, where
 * it is and the day it was done, and its note, then once done a gold Done stamp before the
 * buttons (DoneStamp, data-bucket-stamp). Its buttons for the map's owner (`editable`):
 * move up and down (`onMove(-1|1)`, only while the whole list shows: `canMove`, `first`, `last`)
 * and Edit (`onEdit`), the site's raised quiet buttons, and the site's red delete button
 * (`onDelete`, which asks first). Colours in styles/bucketList.css (.bucket-row and its parts).
 */
function BucketRow({ item, editable = false, canMove = false, first = false, last = false, busy = false, onMove, onEdit, onDelete, onTick = null }) {
  const place = rowPlace(item);
  const day = rowDay(item);
  return (
    // On a phone (19 Dec 2026, the user's report: "Theres not space for the photo. And it looks
    // squashed"): the picture a big print across the top, torn off along a punched perforation
    // (PrintStub), then the tick beside the words, which have the row's whole width, then the
    // stamp and buttons. From sm one line: tick on its stub, picture, words, stamp and buttons
    <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-3 gap-y-4 sm:grid-cols-[auto_auto_minmax(0,1fr)_auto] sm:gap-x-4'>
      <TickStub done={item.done} onTick={!item.done && onTick ? onTick : null} label={`Tick off ${item.title}`} />
      <PrintStub>
        <RowPicture item={item} />
      </PrintStub>
      <div className='grid min-w-0 gap-1'>
        <p className='text-lg font-bold leading-snug [overflow-wrap:anywhere]'>
          {item.done ? <span className='sr-only'>Done: </span> : null}
          {item.title}
        </p>
        {place || day ? (
          <p className='bucket-row-meta grid grid-flow-row gap-x-5 gap-y-1 text-sm sm:grid-flow-col sm:justify-start'>
            {place ? (
              <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-1.5' data-bucket-place=''>
                <FiMapPin aria-hidden='true' className='bucket-row-icon size-4' />
                <span className='[overflow-wrap:anywhere]'>{place}</span>
              </span>
            ) : null}
            {day ? (
              <span className='grid grid-cols-[auto_auto] items-center justify-start gap-1.5' data-bucket-day=''>
                <FiCalendar aria-hidden='true' className='bucket-row-icon size-4' />
                <span>
                  <span className='sr-only'>Done on </span>
                  {day}
                </span>
              </span>
            ) : null}
          </p>
        ) : null}
        {item.notes ? <p className='bucket-row-meta whitespace-pre-line text-sm'>{item.notes}</p> : null}
      </div>
      {item.done || editable ? (
        // After the words: the Done stamp, then the buttons; on a phone a row of its own under
        // them, the stamp on the left and the buttons on the right
        <div
          className={`col-span-full grid grid-flow-col items-center gap-2 sm:col-span-1 sm:justify-end sm:gap-4 ${item.done ? 'justify-between' : 'justify-end'}`}
        >
          {item.done ? <DoneStamp roomy={!editable} /> : null}
          {editable ? <RowActions item={item} canMove={canMove} first={first} last={last} busy={busy} onMove={onMove} onEdit={onEdit} onDelete={onDelete} /> : null}
        </div>
      ) : null}
    </div>
  );
}

// A punched notch where a perforation meets the row's edge, showing the page's ground (the
// tickets', common/StubTicket.jsx): half of it cut off by the row
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold-muted atlas-navy';

// Its tick on a stub (19 Dec 2026, the user's wish: "just a tiny bit more style"): the tick (a
// gold disc with a tick once done, else an empty ring), then a dashed perforation running the
// row's whole height (out through its padding, 0.75rem: styles/bucketList.css .bucket-row),
// punched where it meets the top and bottom edges; from sm. On a phone the tick sits beside the
// title's first line, the perforation being the picture's (PrintStub). Hidden from screen
// readers, which hear "Done:" with the name. The empty list's ticket has one too (BucketEmptyTicket),
// over two rows until xl (`className`). Given `onTick` (a thing still to do, for the map's editors;
// 20 Dec 2026, the user's wish: "i should be able to click the circle on the left to mark it as
// done"), the ring is a button named `label`, a faint tick in it when pointed at or focused, its
// pressable area a little bigger than the ring (styles/bucketList.css .bucket-tick-button)
export function TickStub({ done, className = '', onTick = null, label = '' }) {
  return (
    <span aria-hidden={onTick ? undefined : 'true'} className={`relative grid place-items-center self-start sm:self-stretch sm:pr-4 ${className}`} data-bucket-stub=''>
      {onTick ? (
        <button
          type='button'
          onClick={onTick}
          aria-label={label}
          title='Tick it off'
          className='bucket-tick-button relative grid place-items-center rounded-full before:absolute before:-inset-2'
          data-bucket-tick-button=''
        >
          <span className='bucket-tick grid size-7 place-items-center rounded-full'>
            <FiCheck aria-hidden='true' className='bucket-tick-hint size-4' strokeWidth={3} />
          </span>
        </button>
      ) : (
        <span className='bucket-tick grid size-7 place-items-center rounded-full'>{done ? <FiCheck className='size-4' strokeWidth={3} /> : null}</span>
      )}
      <span aria-hidden='true' data-bucket-perforation='' className='bucket-perforation absolute -inset-y-3 right-0 hidden border-r-2 border-dashed sm:block' />
      <span aria-hidden='true' className={`${NOTCH} -right-[0.5625rem] -top-[1.375rem] hidden sm:block`} />
      <span aria-hidden='true' className={`${NOTCH} -right-[0.5625rem] -bottom-[1.375rem] hidden sm:block`} />
    </span>
  );
}

// On a phone, the picture is a big print across the top of the ticket, torn off along a dashed
// perforation across the whole row (19 Dec 2026, the user's reports: on a phone the rows lost
// their style, then "Theres not space for the photo. And it looks squashed"): first in the row
// (order-first) and its whole width, the perforation in the middle of the gap under it (the
// row's gap-y-4, 1rem; out through its padding, 1.25rem on the left and 1rem on the right:
// styles/bucketList.css .bucket-row), punched where it meets the row's sides, as the tick's stub
// is top and bottom. From sm just the picture's cell, the tick's stub having the perforation.
// The empty list's ticket has one too (BucketEmptyTicket)
export function PrintStub({ children }) {
  return (
    <div className='relative order-first col-span-full grid justify-items-center px-2 pb-2 pt-1 sm:order-none sm:col-span-1 sm:p-0' data-bucket-print-stub=''>
      {children}
      <span aria-hidden='true' className='contents sm:hidden' data-bucket-tear=''>
        <span className='bucket-perforation absolute -bottom-[0.5625rem] -left-5 -right-4 border-t-2 border-dashed' data-bucket-tear-line='' />
        <span className={`${NOTCH} -bottom-[1.125rem] -left-[1.875rem]`} />
        <span className={`${NOTCH} -bottom-[1.125rem] -right-[1.625rem]`} />
      </span>
    </div>
  );
}

// "Done", pressed on in gold as the site's Saved stamp is in green (16 Dec 2026, the user's wish):
// a double frame, tilted; the wrapper's padding keeps the tilted corners inside the row. Smaller
// and with no tick on a phone, so it fits beside the buttons at 360px; none narrower than that,
// unless it has the strip to itself (`roomy`: no buttons). Hidden from screen readers, which hear
// "Done:" with the name.
function DoneStamp({ roomy = false }) {
  return (
    <span aria-hidden='true' className={`grid px-1 py-1.5 ${roomy ? '' : 'max-[360px]:hidden'}`} data-bucket-stamp=''>
      <span className='bucket-stamp grid -rotate-6 grid-flow-col items-center gap-1.5 rounded-md border-4 border-double px-2 py-1 font-travel text-sm uppercase leading-none tracking-widest sm:px-3 sm:text-lg'>
        <FiCheck className='hidden size-4 sm:block' strokeWidth={3} />
        <span>Done</span>
      </span>
    </span>
  );
}

// The editors' buttons: move up and down, Edit, and the site's red delete. While a move is being
// saved (`busy`) the arrows stay enabled and a press is ignored: disabling the button that has
// focus made the browser drop focus to the top of the page (2 Jan 2027, the browser test run's
// finding 18). `data-bucket-move` is how the list finds them to keep focus on the moved thing
// (BucketListSection)
function RowActions({ item, canMove, first, last, busy, onMove, onEdit, onDelete }) {
  const press = (step) => () => {
    if (!busy) onMove(step);
  };
  return (
    <div className='grid grid-flow-col items-center gap-2' data-bucket-actions=''>
      {canMove ? (
        <>
          <MapIconButton quiet small disabled={first} label={`Move ${item.title} up`} onClick={press(-1)} data-bucket-move='up'>
            <PlaneArrow way='up' className='size-4' />
          </MapIconButton>
          <MapIconButton quiet small disabled={last} label={`Move ${item.title} down`} onClick={press(1)} data-bucket-move='down'>
            <PlaneArrow way='down' className='size-4' />
          </MapIconButton>
        </>
      ) : null}
      <Button small quiet ariaLabel={`Edit ${item.title}`} onClick={onEdit}>
        <FiEdit2 aria-hidden='true' className='size-3.5 self-center' />
        <span aria-hidden='true'>Edit</span>
      </Button>
      {/* The site's one delete button, as on moments, goals and the map's bucket list */}
      <MapIconButton danger small label={`Delete ${item.title}`} onClick={onDelete} data-bucket-delete={item.id}>
        <FaTrashAlt aria-hidden='true' />
      </MapIconButton>
    </div>
  );
}

// The row's picture, 16:10, cropped to fill (data-bucket-picture: photo, poster or none): the
// next of rowPictures when one won't load (a signed photo link out of date, a poster missing). On
// a phone a big print the row's width (up to 24rem), a photo's display copy where the browser
// wants it (srcSet), and with nothing to show a low dashed strip; from sm a small print
// How wide the picture is drawn, for a photo's srcSet: the row's width on a phone, at most 24rem
const PICTURE_SIZES = '(min-width: 640px) 96px, min(24rem, 100vw - 5rem)';

function RowPicture({ item }) {
  const pictures = rowPictures(item);
  const [failed, setFailed] = useState(0);
  const picture = pictures[failed] || null;
  const next = () => setFailed((n) => n + 1);
  // A print, tilted one way on odd rows and the other on even ones (19 Dec 2026), a big one less
  const box =
    'grid w-full max-w-[24rem] -rotate-1 overflow-hidden rounded-sm sm:w-24 sm:max-w-none sm:-rotate-2 [li:nth-child(even)_&]:rotate-1 sm:[li:nth-child(even)_&]:rotate-2';
  if (!picture) {
    return (
      <span aria-hidden='true' className={`${box} bucket-row-blank aspect-[4/1] place-items-center sm:aspect-[16/10]`} data-bucket-picture='none'>
        <FiGlobe className='size-6' strokeWidth={1.5} />
      </span>
    );
  }
  return (
    <span aria-hidden='true' className={`${box} bucket-row-picture aspect-[16/10]`} data-bucket-picture={picture.kind}>
      {picture.kind === 'photo' ? (
        <img
          key={picture.src}
          src={picture.src}
          srcSet={picture.srcSet || undefined}
          sizes={picture.srcSet ? PICTURE_SIZES : undefined}
          alt=''
          loading='lazy'
          decoding='async'
          onError={next}
          className='size-full object-cover'
        />
      ) : (
        <picture key={picture.poster.name} className='contents'>
          <source type='image/avif' srcSet={posterUrl(picture.poster.name, 'avif')} />
          <img src={posterUrl(picture.poster.name, 'webp')} alt='' loading='lazy' decoding='async' onError={next} className='size-full object-cover' />
        </picture>
      )}
    </span>
  );
}

export default BucketRow;
