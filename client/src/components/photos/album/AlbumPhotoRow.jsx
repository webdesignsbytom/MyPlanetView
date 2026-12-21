import React, { memo } from 'react';
// Icons
import { FaCalendarAlt, FaCheck, FaMapMarkerAlt, FaSuitcaseRolling } from 'react-icons/fa';
// Styles: the slim ticket's (its stub, perforation, notches and dashed line)
import '@/styles/stubTicket.css';
// Components
import PhotoThumbFace from '@/components/photos/PhotoThumbFace';
// Utils
import { photoLabel } from '@/utils/photos/photoLabel';
import { photoName } from '@/utils/photos/albumLayout';
import { formatDay } from '@/utils/functions/dates';

// The list's columns where the gallery has room (AlbumGallery's `wide`): the photo's stub, its
// name, where, taken, its trip and tags, the headings above (AlbumRowHeadings) the same
export const ROW_COLUMNS = 'grid-cols-[8.5rem_minmax(0,1.5fr)_minmax(0,1.3fr)_9.5rem_minmax(0,1fr)_minmax(0,1.1fr)]';
// Narrower, the photo's stub and its words stacked beside it
const STACKED_COLUMNS = 'grid-cols-[7.5rem_minmax(0,1fr)]';
const NOTCH = 'stub-ticket-notch absolute z-[2] size-5 rounded-full';
const NOTCH_AT = { wide: 'left-[calc(8.5rem-1px-0.625rem)]', stacked: 'left-[calc(7.5rem-1px-0.625rem)]' };
const HEADING = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';
// The most tags shown on a row; the rest counted ("+2")
const TAGS_SHOWN = 3;

/** When it was taken ("3 Feb 2024"), else when it was added, said so; `taken` false for the latter. */
function photoDay(photo) {
  if (photo?.takenAt) return { taken: true, words: formatDay(photo.takenAt) };
  if (photo?.addedAt) return { taken: false, words: `Added ${formatDay(photo.addedAt)}` };
  return null;
}

/** A row's tags as small pills, the first few, then how many more. */
function RowTags({ tags }) {
  if (!tags?.length) return null;
  const more = tags.length - TAGS_SHOWN;
  return (
    <span className='leading-7' data-album-row-tags=''>
      {tags.slice(0, TAGS_SHOWN).map((tag) => (
        <span key={tag} className='mr-1.5 inline-block rounded-full border border-atlas-gold-muted/70 bg-atlas-deep/50 px-2 text-xs leading-5 text-atlas-cream'>
          {tag}
        </span>
      ))}
      {more > 0 ? <span className='text-xs text-atlas-muted'>+{more}</span> : null}
    </span>
  );
}

/** A fact with its gold icon, in the stacked row: where, when, the trip. */
function Fact({ icon, children, muted = false }) {
  if (!children) return null;
  return (
    <span className={`grid grid-cols-[1rem_minmax(0,1fr)] items-baseline gap-1.5 text-sm ${muted ? 'text-atlas-muted' : ''}`}>
      <span aria-hidden='true' className='translate-y-0.5 text-xs text-atlas-gold'>
        {icon}
      </span>
      <span className='truncate'>{children}</span>
    </span>
  );
}

/**
 * The column headings over the photo album's list where it has room for its columns (22 Dec
 * 2026, the user's pick from the design lab: "option 8"), lined up with every row's. Hidden from
 * screen readers: each row's own name says it all.
 */
export function AlbumRowHeadings() {
  return (
    <div aria-hidden='true' className={`grid ${ROW_COLUMNS} border-b border-atlas-gold-muted px-px pb-2`} data-album-row-headings=''>
      <span className={`${HEADING} text-center`}>Photo</span>
      <span className={`${HEADING} pl-4`}>Name</span>
      <span className={`${HEADING} px-3`}>Where</span>
      <span className={`${HEADING} px-3`}>Taken</span>
      <span className={`${HEADING} px-3`}>Trip</span>
      <span className={`${HEADING} px-3`}>Tags</span>
    </div>
  );
}

/**
 * One photo in the photo album's list, a slim ticket (22 Dec 2026, the user's pick from the
 * design lab, "option 8": the table's columns, the ticket's look): the photo filling its stub to
 * the ticket's edge with no frame, the ticket's dashed line over it, behind a dashed perforation
 * punched at both ends; then, where the gallery has room (`wide`), its name, where, when it was
 * taken, its trip (`tripName(id)`) and tags, each under its heading (AlbumRowHeadings); narrower,
 * the same words stacked beside the photo. A video's length and a hidden photo's mark are on its
 * picture. Pressing it opens it, or chooses it while photos are being chosen (`selecting`,
 * `chosen`: a tick on the photo and the brighter gold edge). `place` is where it was taken, as
 * its tile says (albumLayout photoPlace); a row repeats it only when it isn't its name.
 */
function AlbumPhotoRow({ photo, place = null, selecting = false, chosen = false, onPress, wide = false, tripName = null }) {
  const label = photoLabel(photo);
  const name = photoName(photo, place);
  const where = place && place !== name ? place : null;
  const day = photoDay(photo);
  const trip = photo.tripId && tripName ? tripName(photo.tripId) : null;
  const cell = 'min-w-0 px-3 py-2';
  return (
    <span
      className={`stub-ticket stub-ticket-slim stub-ticket-link relative grid overflow-hidden ${chosen ? 'stub-ticket-you' : ''}`}
      data-album-photo-row={wide ? 'wide' : 'stacked'}
    >
      <button
        type='button'
        onClick={() => onPress(photo)}
        aria-label={selecting ? `Choose ${label}` : `Open ${label}`}
        aria-pressed={selecting ? chosen : undefined}
        data-album-photo={photo.id}
        data-ticket-open=''
        className={`grid w-full cursor-pointer items-center rounded-[11px] text-left text-sm text-atlas-cream focus-visible:outline-offset-[-3px] ${wide ? ROW_COLUMNS : STACKED_COLUMNS}`}
      >
        <span aria-hidden='true' className='relative grid h-full min-h-[5.5rem] border-r-2 border-dashed border-atlas-gold-muted' data-album-row-stub=''>
          <span className='absolute inset-0 grid overflow-hidden bg-atlas-deep' data-album-row-photo=''>
            <PhotoThumbFace photo={photo} />
          </span>
          {selecting ? (
            <span
              className={`absolute top-1.5 right-1.5 z-[1] grid size-6 place-items-center rounded-full border-2 text-xs ${
                chosen ? 'border-atlas-gold-bright bg-atlas-gold-bright text-atlas-night' : 'border-photo-white bg-photo-stage/50'
              }`}
              data-album-row-check={chosen ? 'chosen' : ''}
            >
              {chosen ? <FaCheck /> : null}
            </span>
          ) : null}
        </span>
        {wide ? (
          <>
            <span className={`${cell} line-clamp-2 pl-4 text-base font-semibold`}>{name}</span>
            <span className={`${cell} ${where ? '' : 'text-atlas-muted'}`}>{where ?? '–'}</span>
            <span className={`${cell} whitespace-nowrap tabular-nums ${day?.taken ? '' : 'text-atlas-muted'}`}>{day?.words ?? '–'}</span>
            <span className={`${cell} ${trip ? '' : 'text-atlas-muted'}`}>{trip ?? '–'}</span>
            <span className={`${cell} pr-4`}>{photo.tags?.length ? <RowTags tags={photo.tags} /> : <span className='text-atlas-muted'>–</span>}</span>
          </>
        ) : (
          <span className='grid min-w-0 content-center gap-1 px-4 py-3'>
            <span className='truncate text-base font-semibold'>{name}</span>
            <Fact icon={<FaMapMarkerAlt />}>{where}</Fact>
            <Fact icon={<FaCalendarAlt />} muted={!day?.taken}>
              {day ? (day.taken ? `Taken ${day.words}` : day.words) : null}
            </Fact>
            <Fact icon={<FaSuitcaseRolling />}>{trip}</Fact>
            <RowTags tags={photo.tags} />
          </span>
        )}
      </button>
      <span aria-hidden='true' className='stub-ticket-line' data-ticket-line='' />
      <span aria-hidden='true' className={`${NOTCH} ${wide ? NOTCH_AT.wide : NOTCH_AT.stacked} -top-2.5`} />
      <span aria-hidden='true' className={`${NOTCH} ${wide ? NOTCH_AT.wide : NOTCH_AT.stacked} -bottom-2.5`} />
    </span>
  );
}

export default memo(AlbumPhotoRow);
