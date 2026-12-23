import React from 'react';
import { FaLandmark, FaThumbtack } from 'react-icons/fa';
// Utils
import { formatMomentDate } from '@/utils/moments/momentDates';
import NewTabHint from '@/components/common/NewTabHint';

const CREDIT_LINK = 'underline underline-offset-2 hover:text-colour6';

// One landmark in the country ticket: its photo as a print in a white frame (`photo-white`, never
// the atlas look's cream: 15 Dec 2026, the user's wish; tilted a
// little, alternately), its name, and the photo's credit as its licence asks: the author,
// linked to the photo's Wikimedia Commons page, and the licence, linked to its text.
// `photo` comes from landmarkPhotoInfo; without one (or before the credits load) the
// frame holds the landmark icon. The photo is decorative (alt ''): the name is the caption.
// `moments`: the map's moments that happened here, each a pinned line with its date (the
// first two, then how many more).
const MOMENTS_SHOWN = 2;

// `mark`: 'stamped' (the passport, from a confirmed photo), 'ticked' ("been here", which
// stamps the passport too: 23 Nov 2026, the user's decision) or null: either way "Stamped in
// your passport" for the map's editors (`yours`; 16 Dec 2026, the user's wording), "Stamped in
// the passport" for a viewer, the same on every card. `onOpen(landmark)`: the photo and the name are one
// button that opens the landmark's own card (LandmarkDialog: about it, and an editor's "Been
// here" tick), 15 Dec 2026, the user's wish: a tick on some cards and none on others looked
// uneven.
function LandmarkCard({ landmark, photo, moments = [], mark = null, yours = false, onOpen = null }) {
  const picture = (
    <>
      <div className='aspect-[4/3] overflow-hidden border-4 border-photo-white bg-colour9/10 shadow-paper transition-transform group-odd:-rotate-1 group-even:rotate-1'>
        {/* The picture fills the frame, so the photo's h-full has a height to fill and
            object-cover crops every shape to the 4:3 print */}
        {photo ? (
          <picture className='block h-full w-full'>
            <source type='image/avif' srcSet={photo.avif} />
            <img
              src={photo.webp}
              alt=''
              width={photo.width}
              height={photo.height}
              loading='lazy'
              decoding='async'
              referrerPolicy='no-referrer'
              className='block h-full w-full object-cover'
            />
          </picture>
        ) : (
          <span aria-hidden='true' className='grid h-full place-items-center text-colour9/60'>
            <FaLandmark className='h-8 w-8' />
          </span>
        )}
      </div>
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2 text-sm font-medium leading-snug'>
        <span className='underline-offset-2 group-hover/open:underline'>
          {landmark.name}
          {landmark.isUnesco ? <span className='sr-only'> (UNESCO World Heritage Site)</span> : null}
        </span>
        {landmark.isUnesco ? <FaLandmark aria-hidden='true' className='h-3.5 w-3.5 translate-y-0.5 text-colour9' /> : null}
      </span>
    </>
  );
  return (
    <li className='group'>
      <figure className='grid content-start gap-2'>
        {onOpen ? (
          <button
            type='button'
            onClick={() => onOpen(landmark)}
            aria-haspopup='dialog'
            className='group/open grid content-start gap-2 rounded-sm text-left transition-transform hover:-translate-y-0.5 motion-reduce:transition-none motion-reduce:hover:translate-y-0'
            data-landmark-open={landmark.id}
          >
            {picture}
          </button>
        ) : (
          <div className='grid content-start gap-2'>{picture}</div>
        )}
        <figcaption className='grid gap-0.5'>
          {mark ? (
            <span className='text-xs font-semibold text-poster-red-deep' data-landmark-mark={mark}>
              {yours ? 'Stamped in your passport' : 'Stamped in the passport'}
            </span>
          ) : null}
          {photo ? (
            <span className='text-xs leading-snug opacity-80 [overflow-wrap:anywhere]'>
              Photo:{' '}
              <a href={photo.source} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
                {photo.author}
                <NewTabHint />
              </a>
              {photo.licence ? ', ' : null}
              {photo.licence && photo.licenceUrl ? (
                <a href={photo.licenceUrl} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
                  {photo.licence}
                  <NewTabHint />
                </a>
              ) : (
                photo.licence
              )}
            </span>
          ) : null}
          {moments.length ? (
            <ul className='grid gap-0.5 pt-1 text-xs leading-snug' aria-label={`Moments at ${landmark.name}`}>
              {moments.slice(0, MOMENTS_SHOWN).map((moment) => {
                const when = formatMomentDate(moment);
                return (
                  <li key={moment.id} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-1.5'>
                    <FaThumbtack aria-hidden='true' className='h-3 w-3 translate-y-0.5 text-poster-red' />
                    <span>
                      <span className='font-semibold'>{moment.title}</span>
                      {when ? `, ${when}` : ''}
                    </span>
                  </li>
                );
              })}
              {moments.length > MOMENTS_SHOWN ? <li className='pl-4.5 opacity-80'>and {moments.length - MOMENTS_SHOWN} more</li> : null}
            </ul>
          ) : null}
        </figcaption>
      </figure>
    </li>
  );
}

export default LandmarkCard;
