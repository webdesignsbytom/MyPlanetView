import React, { useState } from 'react';
// Icons: Feather's thin outline set, crisp at small sizes (16 Dec 2026, the user's report: Font
// Awesome's solid shapes looked blurry at 12 to 13 pixels)
import { FiArrowDown, FiArrowUp, FiCalendar, FiCheck, FiEdit2, FiGlobe, FiMapPin } from 'react-icons/fi';
import { FaTrashAlt } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import MapIconButton from '@/components/map/MapIconButton';
// Utils
import { posterUrl } from '@/utils/map/posterData';
import { rowDay, rowPictures, rowPlace } from '@/utils/bucketList/bucketRows';

/**
 * One thing on the bucket list page's list (16 Dec 2026, the user's design): a navy card with a
 * gold edge on the ivory page, as the numbers card, a gold edge down its left once done; its tick
 * (a gold disc with a tick, else an empty ring: ticking off is on the map), its picture (rowPictures: the tick's photo,
 * then its place's poster, the next tried when one won't load, else a globe), its name, where
 * it is and the day it was done, and its note, then once done a gold Done stamp before the
 * buttons (DoneStamp, data-bucket-stamp). Its buttons for the map's editors (`editable`):
 * move up and down (`onMove(-1|1)`, only while the whole list shows: `canMove`, `first`, `last`)
 * and Edit (`onEdit`), the site's raised quiet buttons, and the site's red delete button
 * (`onDelete`, which asks first). Colours in styles/bucketList.css (.bucket-row and its parts).
 */
function BucketRow({ item, editable = false, canMove = false, first = false, last = false, busy = false, onMove, onEdit, onDelete }) {
  const place = rowPlace(item);
  const day = rowDay(item);
  return (
    <div className='grid grid-cols-[auto_auto_minmax(0,1fr)] items-center gap-x-3 gap-y-3 sm:grid-cols-[auto_auto_minmax(0,1fr)_auto] sm:gap-x-4'>
      <TickStub done={item.done} />
      <RowPicture item={item} />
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
          {item.done ? <DoneStamp /> : null}
          {editable ? <RowActions item={item} canMove={canMove} first={first} last={last} busy={busy} onMove={onMove} onEdit={onEdit} onDelete={onDelete} /> : null}
        </div>
      ) : null}
    </div>
  );
}

// A punched notch where the perforation meets the row's edge, showing the page's ground (the
// tickets', common/StubTicket.jsx): half of it cut off by the row
const NOTCH = 'absolute -right-[0.5625rem] hidden size-5 rounded-full border border-atlas-gold-muted atlas-leather sm:block';

// Its tick on a stub (19 Dec 2026, the user's wish: "just a tiny bit more style"): the tick (a
// gold disc with a tick once done, else an empty ring), then a dashed perforation running the
// row's whole height (out through its padding, 0.75rem: styles/bucketList.css .bucket-row),
// punched where it meets the top and bottom edges; from sm, as on a phone the buttons are a row
// of their own under the words, which the perforation would squeeze. Hidden from screen readers,
// which hear "Done:" with the name. The empty list's ticket has one too (BucketEmptyTicket)
export function TickStub({ done }) {
  return (
    <span aria-hidden='true' className='relative grid place-items-center self-stretch sm:pr-4' data-bucket-stub=''>
      <span className='bucket-tick grid size-7 place-items-center rounded-full'>{done ? <FiCheck className='size-4' strokeWidth={3} /> : null}</span>
      <span data-bucket-perforation='' className='bucket-perforation absolute -inset-y-3 right-0 hidden border-r-2 border-dashed sm:block' />
      <span className={`${NOTCH} -top-[1.375rem]`} />
      <span className={`${NOTCH} -bottom-[1.375rem]`} />
    </span>
  );
}

// "Done", pressed on in gold as the site's Saved stamp is in green (16 Dec 2026, the user's wish):
// a double frame, tilted; the wrapper's padding keeps the tilted corners inside the row. Smaller
// and with no tick on a phone, so it fits beside the buttons at 360px; none narrower than that.
// Hidden from screen readers, which hear "Done:" with the name.
function DoneStamp() {
  return (
    <span aria-hidden='true' className='grid px-1 py-1.5 max-[360px]:hidden' data-bucket-stamp=''>
      <span className='bucket-stamp grid -rotate-6 grid-flow-col items-center gap-1.5 rounded-md border-4 border-double px-2 py-1 font-travel text-sm uppercase leading-none tracking-widest sm:px-3 sm:text-lg'>
        <FiCheck className='hidden size-4 sm:block' strokeWidth={3} />
        <span>Done</span>
      </span>
    </span>
  );
}

// The editors' buttons: move up and down, Edit, and the site's red delete
function RowActions({ item, canMove, first, last, busy, onMove, onEdit, onDelete }) {
  return (
    <div className='grid grid-flow-col items-center gap-2' data-bucket-actions=''>
      {canMove ? (
        <>
          <MapIconButton quiet small disabled={first || busy} label={`Move ${item.title} up`} onClick={() => onMove(-1)}>
            <FiArrowUp aria-hidden='true' className='size-4' />
          </MapIconButton>
          <MapIconButton quiet small disabled={last || busy} label={`Move ${item.title} down`} onClick={() => onMove(1)}>
            <FiArrowDown aria-hidden='true' className='size-4' />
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
// next of rowPictures when one won't load (a signed photo link out of date, a poster missing)
function RowPicture({ item }) {
  const pictures = rowPictures(item);
  const [failed, setFailed] = useState(0);
  const picture = pictures[failed] || null;
  const next = () => setFailed((n) => n + 1);
  // A small print, tilted one way on odd rows and the other on even ones (19 Dec 2026)
  const box = 'grid aspect-[16/10] w-16 -rotate-2 overflow-hidden rounded-sm sm:w-24 [li:nth-child(even)_&]:rotate-2';
  if (!picture) {
    return (
      <span aria-hidden='true' className={`${box} bucket-row-blank place-items-center`} data-bucket-picture='none'>
        <FiGlobe className='size-6' strokeWidth={1.5} />
      </span>
    );
  }
  return (
    <span aria-hidden='true' className={`${box} bucket-row-picture`} data-bucket-picture={picture.kind}>
      {picture.kind === 'photo' ? (
        <img key={picture.src} src={picture.src} alt='' loading='lazy' decoding='async' onError={next} className='size-full object-cover' />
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
