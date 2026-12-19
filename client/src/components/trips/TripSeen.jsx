import React from 'react';
// Icons
import { FaBinoculars, FaCalendarAlt, FaCamera, FaCheckCircle, FaLandmark } from 'react-icons/fa';
// Hooks
import useTripSeen from '@/hooks/useTripSeen';
// Styles: the slim ticket's (the stub, its perforation and notches)
import '@/styles/stubTicket.css';
// Components
import PaperCard from '@/components/common/PaperCard';
import TripSeenPicture from './TripSeenPicture';
// Utils
import { ONE_SHOT_BY_KEY } from '@/utils/oneShots/oneShotItems';
import { seenWords } from '@/utils/oneShots/oneShotWords';
import { photoCountWords } from '@/utils/photos/photoFolders';

// What a landmark's line says; a World Heritage Site's own words are its stamp's from sm, so
// they're said by the line for screen readers only there (TripSeenTicket)
const landmarkLine = (landmark) => (landmark.how === 'photo' ? `Stamped by ${photoCountWords(landmark.photoCount)}` : 'Ticked as been here');

// A punched notch at each end of the stub's perforation, showing the card's own colour
const NOTCH = 'stub-ticket-notch absolute -right-2.5 size-5 rounded-full';

/**
 * One thing seen, as a slim ticket (20 Dec 2026, the user's wish: "style this seen on trips
 * section a bit better in our cool style"), as the trip's stops are: its photo on the stub,
 * reaching the ticket's dashed line with no frame (else `icon` as a stamp), behind a dashed
 * perforation punched at both ends; its name in capitals, and how it was seen (`lineIcon`). A World Heritage Site wears a
 * tilted gold rubber stamp from sm (said in its line on a phone).
 */
function TripSeenTicket({ picture, icon, lineIcon = icon, name, line, heritage = false, ...rest }) {
  return (
    <li className='stub-ticket stub-ticket-slim relative grid grid-cols-[5.5rem_minmax(0,1fr)] overflow-hidden sm:grid-cols-[6.5rem_minmax(0,1fr)_auto]' {...rest}>
      <span aria-hidden='true' className='stub-ticket-stub relative grid border-r-2 border-dashed py-1 pl-1' data-seen-stub=''>
        <TripSeenPicture photo={picture} icon={icon} />
        <span className={`${NOTCH} -top-2.5`} />
        <span className={`${NOTCH} -bottom-2.5`} />
      </span>
      <span className='grid min-w-0 content-center gap-1 px-4 py-3'>
        <span className='font-bold uppercase leading-tight tracking-wide text-atlas-title' data-seen-name=''>
          {name}
        </span>
        <span className='grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-1.5 text-sm'>
          <span aria-hidden='true' className='translate-y-0.5 text-atlas-gold'>
            {lineIcon}
          </span>
          <span>
            {line}
            {heritage ? <span className='sm:sr-only'> · World Heritage Site</span> : null}
          </span>
        </span>
      </span>
      {heritage ? (
        <span
          aria-hidden='true'
          className='mr-4 hidden size-[4.5rem] rotate-12 place-items-center self-center rounded-full border-4 border-double border-atlas-gold text-center text-[0.55rem] font-bold uppercase leading-tight tracking-wide text-atlas-gold sm:grid'
          data-seen-heritage=''
        >
          World
          <br />
          Heritage
        </span>
      ) : null}
    </li>
  );
}

/** A group's heading: its icon in a gold ring, its name in gold capitals and a gold rule after. */
function SeenHeading({ id, icon, count, children }) {
  return (
    <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
      <h3 id={id} className='grid grid-flow-col items-center justify-start gap-2.5 text-sm font-bold uppercase tracking-xl text-atlas-gold'>
        <span aria-hidden='true' className='grid size-8 place-items-center rounded-full border border-atlas-gold'>
          {icon}
        </span>
        {children}
        <span aria-hidden='true' className='font-normal'>
          · {count}
        </span>
      </h3>
      <span aria-hidden='true' className='atlas-rule h-px' />
    </div>
  );
}

/**
 * What was seen on the trip (docs/API.md "Seen on a trip"; 15 Dec 2026, the user's wish: "the
 * 2015 trip i went to somewhere and saw a monument and a bear ... i also see them in my 2015
 * folder"): the landmarks its photos stamped or its stops ticked, and the Life's One Shots seen
 * on it, each a slim ticket with a photo of it from the trip when there's one (TripSeenTicket).
 * Nothing shows until there's something to show. A share link (`shareCode`) shows the trip's.
 */
function TripSeen({ trip, shareCode = null }) {
  const { seen } = useTripSeen({ tripId: trip.id, shareCode });
  const landmarks = seen?.landmarks ?? [];
  const oneShots = (seen?.oneShots ?? []).filter((shot) => ONE_SHOT_BY_KEY.has(shot.itemKey));
  if (!landmarks.length && !oneShots.length) return null;

  return (
    <PaperCard strip title='Seen on this trip' titleId='trip-seen-heading'>
      <div className='grid gap-6' data-trip-seen=''>
        {landmarks.length ? (
          <section className='grid gap-3' aria-labelledby='trip-seen-landmarks'>
            <SeenHeading id='trip-seen-landmarks' icon={<FaLandmark />} count={landmarks.length}>
              Landmarks
            </SeenHeading>
            <ul className='grid gap-3 lg:grid-cols-2'>
              {landmarks.map((landmark) => (
                <TripSeenTicket
                  key={landmark.id}
                  data-seen-landmark={landmark.slug}
                  picture={landmark.photo}
                  // The stub: its photo, else a landmark's stamp; the line: how it was seen
                  icon={<FaLandmark />}
                  lineIcon={landmark.how === 'photo' ? <FaCamera /> : <FaCheckCircle />}
                  name={landmark.name}
                  line={landmarkLine(landmark)}
                  heritage={landmark.isUnesco}
                />
              ))}
            </ul>
          </section>
        ) : null}
        {oneShots.length ? (
          <section className='grid gap-3' aria-labelledby='trip-seen-one-shots'>
            <SeenHeading id='trip-seen-one-shots' icon={<FaBinoculars />} count={oneShots.length}>
              Life’s One Shots
            </SeenHeading>
            <ul className='grid gap-3 lg:grid-cols-2'>
              {oneShots.map((shot) => (
                <TripSeenTicket
                  key={shot.itemKey}
                  data-seen-one-shot={shot.itemKey}
                  picture={shot.photo}
                  icon={<FaBinoculars />}
                  lineIcon={<FaCalendarAlt />}
                  name={ONE_SHOT_BY_KEY.get(shot.itemKey).name}
                  line={seenWords(shot) || 'On this trip'}
                />
              ))}
            </ul>
          </section>
        ) : null}
      </div>
    </PaperCard>
  );
}

export default TripSeen;
