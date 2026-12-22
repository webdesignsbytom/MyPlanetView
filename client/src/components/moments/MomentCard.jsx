import React, { useEffect, useRef, useState } from 'react';
// Icons
import { FaPen, FaTrashAlt } from 'react-icons/fa';
import { IoEyeOff, IoLocationSharp } from 'react-icons/io5';
// Api
import { deleteMoment } from '@/api/travelApi';
// Components
import MomentStamp from './MomentStamp';
import InlineAlert from '@/components/common/InlineAlert';
import MapIconButton from '@/components/map/MapIconButton';
import ConfirmModal from '@/components/modals/ConfirmModal';
// Utils
import { MOMENT_KIND_LABELS } from '@/utils/moments/momentKinds';
import { formatMomentDate } from '@/utils/moments/momentDates';
import { countryName } from '@/utils/map/countries';
import { googleMapsUrl, spotAudience } from '@/utils/moments/momentSpots';
import { listNames, momentCompany } from '@/utils/moments/peopleMet';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';

// A photo's tile: the site's white frame, or the photo alone (`plainPhotos`), the tiles touching
// with no gap across or down (18 Dec 2026, the user's wish), a focused one raised so its ring
// isn't covered
const FRAMED_PHOTO = `border-2 ${PHOTO_FRAME}`;
const PLAIN_PHOTO = 'relative bg-poster-ink/10 focus-visible:z-10';

/**
 * One moment, as a note in the list: its kind's stamp, the title, the kind, when and where,
 * the story, who it's about and its photos (each opens with `onOpenPhoto`). A hidden one
 * says so (editors only see those). Editors get Edit (`onEdit`) and Delete, small round icons at
 * its top right, and Delete asks first in a pop-up in the middle of the screen (15 Dec 2026, the
 * user's wish: two buttons under it, then a sentence and two more in their place, were a mess). `headingLevel` is its title's level in the page. `showCountry` adds the country
 * (a trip's list, where moments are in several). `focusTitle`: just saved, so focus
 * moves to its title (the form it came from has gone). `plainPhotos` (a country's ticket;
 * 16 Dec 2026, the user's wish): the photos with no cream frame round them.
 */
function MomentCard({
  moment,
  headingLevel = 4,
  travellers = [],
  trips = null,
  showCountry = false,
  canEdit = false,
  focusTitle = false,
  onEdit,
  onDeleted,
  onOpenPhoto,
  plainPhotos = false,
}) {
  const photoLook = plainPhotos ? PLAIN_PHOTO : FRAMED_PHOTO;
  const [confirming, setConfirming] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState(null);
  const headingRef = useRef(null);
  const Heading = `h${headingLevel}`;
  const titleId = `moment-${moment.id}`;

  useEffect(() => {
    if (focusTitle) headingRef.current?.focus();
  }, [focusTitle]);

  // "With" only the people who aren't the map's own (on Maya's own map every moment is hers),
  // then the people met there by name (utils/moments/peopleMet.js; 15 Dec 2026, the user's wish)
  const names = momentCompany(moment, travellers);
  const trip = moment.tripId && trips ? trips.find((t) => t.id === moment.tripId) : null;
  const where = [moment.landmark?.name, moment.placeName, showCountry ? countryName(moment.countryCode) : null].filter(Boolean).join(', ');
  const details = [MOMENT_KIND_LABELS[moment.kind], formatMomentDate(moment) || 'No date', where].filter(Boolean).join(' · ');

  const remove = async () => {
    setDeleting(true);
    setError(null);
    try {
      await deleteMoment(moment.id);
      onDeleted(moment.id);
    } catch (err) {
      setError(err.friendlyMessage || 'The moment could not be deleted.');
      setDeleting(false);
    }
  };

  return (
    <li>
      <article
        aria-labelledby={titleId}
        className='paper-aged relative grid grid-cols-reg items-start gap-x-3 gap-y-2.5 border-2 border-dashed border-poster-brown/60 p-3'
      >
        <MomentStamp kind={moment.kind} />
        <div className='grid min-w-0 gap-1.5'>
          <Heading
            id={titleId}
            ref={headingRef}
            tabIndex={-1}
            // Room on its right for the edit and delete icons, which sit in the card's corner: the
            // rest of the card runs the whole width (a column of their own squeezed a phone's title
            // to a word a line)
            className={`break-words font-travel text-lg uppercase leading-tight tracking-wide text-poster-red-deep focus:outline-none ${canEdit ? 'pe-19' : ''}`}
          >
            {moment.title}
          </Heading>
          <p className='text-xs opacity-80'>{details}</p>
          {trip ? <p className='text-xs opacity-80'>On {trip.title}</p> : null}
          {moment.spot ? (
            <p className='grid grid-cols-reg items-start justify-start gap-1.5 text-xs'>
              <IoLocationSharp aria-hidden='true' className='translate-y-0.5 text-poster-red' />
              <span>
                <a href={googleMapsUrl(moment.spot)} target='_blank' rel='noopener noreferrer' referrerPolicy='no-referrer' className='underline'>
                  See the spot on Google Maps<span className='sr-only'> (opens in a new tab)</span>
                </a>
                {canEdit && 'shared' in moment.spot ? ` · ${spotAudience(moment.spot.shared)}` : ''}
              </span>
            </p>
          ) : null}
          {moment.hidden ? (
            <p className='grid grid-cols-reg items-center justify-start gap-1.5 text-xs font-medium text-poster-red-deep'>
              <IoEyeOff aria-hidden='true' />
              Hidden from viewers
            </p>
          ) : null}
          {moment.text ? <p className='whitespace-pre-line break-words text-sm'>{moment.text}</p> : null}
          {names.length ? <p className='text-sm'>With {listNames(names)}</p> : null}
        </div>
        {/* The photos the card's whole width, from under the stamp (19 Dec 2026, the user's wish:
            "not have to start to the right of the icon") */}
        {moment.photos.length ? (
          <ul className={`col-span-full grid grid-cols-4 ${plainPhotos ? 'gap-0' : 'gap-1.5'}`} aria-label={`Photos of ${moment.title}`} data-moment-photos=''>
            {moment.photos.map((photo, i) => (
              <li key={photo.id}>
                {onOpenPhoto ? (
                  <button
                    type='button'
                    onClick={() => onOpenPhoto(photo, { photos: moment.photos })}
                    aria-label={`Open photo ${i + 1} of ${moment.title}`}
                    className={`grid aspect-square w-full overflow-hidden shadow-paper ${photoLook}`}
                    data-plain-photo={plainPhotos ? '' : undefined}
                  >
                    {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
                  </button>
                ) : (
                  <span className={`grid aspect-square overflow-hidden shadow-paper ${photoLook}`} data-plain-photo={plainPhotos ? '' : undefined}>
                    {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
                  </span>
                )}
              </li>
            ))}
          </ul>
        ) : null}
        <div className='col-span-full grid empty:hidden'>
          <InlineAlert>{error}</InlineAlert>
        </div>
        {canEdit ? (
          <div className='absolute right-3 top-3 grid grid-flow-col gap-1.5' data-moment-actions=''>
            <MapIconButton quiet small label={`Edit ${moment.title}`} onClick={onEdit} data-moment-edit=''>
              <FaPen aria-hidden='true' />
            </MapIconButton>
            <MapIconButton danger small busy={deleting} label={`Delete ${moment.title}`} onClick={() => setConfirming(true)} data-moment-delete=''>
              <FaTrashAlt aria-hidden='true' />
            </MapIconButton>
          </div>
        ) : null}
        {confirming ? (
          <ConfirmModal
            portal
            danger
            header='Delete this moment?'
            message={`${moment.title} will be deleted. It can’t be brought back.`}
            confirmLabel='Delete'
            onConfirm={remove}
            onClose={() => setConfirming(false)}
          />
        ) : null}
      </article>
    </li>
  );
}

export default MomentCard;
