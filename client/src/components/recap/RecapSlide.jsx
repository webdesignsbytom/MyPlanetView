import React, { useId } from 'react';
import {
  FaArchway,
  FaBinoculars,
  FaCalendarAlt,
  FaCamera,
  FaFlag,
  FaGlobeAmericas,
  FaGlobeEurope,
  FaSnowflake,
  FaPlaneArrival,
  FaPlaneDeparture,
  FaRulerHorizontal,
  FaStamp,
  FaStar,
  FaTicketAlt,
  FaVideo,
  FaChessRook,
  FaChurch,
  FaGopuram,
  FaLandmark,
  FaLink,
  FaMonument,
  FaMosque,
  FaMountain,
  FaPlay,
  FaRoute,
  FaSynagogue,
  FaToriiGate,
  FaTree,
  FaUniversity,
  FaWater,
} from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import PosterImage from '@/components/map/PosterImage';
import ShareCardPreview from '@/components/shareCard/ShareCardPreview';
import RecapCover from './RecapCover';
import RecapListTicket from './RecapListTicket';
import RecapStories from './RecapStories';
import RadioInput from '@/components/ui/RadioInput';
// Utils
import { countryName } from '@/utils/map/countries';
import { postersFor } from '@/utils/map/posterData';
import { joinNames } from '@/utils/map/travellerNames';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { photoCaption } from '@/utils/photos/photoCaption';
import { landmarkIcon } from '@/utils/recap/landmarkIcon';
import { recapStats } from '@/utils/recap/recapStats';
import { yoursOr } from '@/utils/map/mapOwnerWords';
import useDistanceUnit from '@/hooks/useDistanceUnit';
import { formatMomentDate } from '@/utils/moments/momentDates';
import { momentKindIcon } from '@/components/moments/momentKindIcons';

const count = (n) => Number(n || 0).toLocaleString('en-GB');
const word = (n, one, many) => (n === 1 ? one : many);
const MAX_POSTERS = 8;
// The year in numbers' pictures (utils/recap/recapStats.js keys)
const STAT_ICONS = {
  countries: FaGlobeEurope,
  newCountries: FaFlag,
  continents: FaGlobeAmericas,
  specialPlaces: FaSnowflake,
  trips: FaRoute,
  days: FaCalendarAlt,
  flights: FaPlaneDeparture,
  distance: FaRulerHorizontal,
  airports: FaPlaneArrival,
  airlines: FaTicketAlt,
  photos: FaCamera,
  videos: FaVideo,
  stamps: FaStamp,
  // Life's One Shots' own picture (the map's toolbar), so the moments take a star
  oneShots: FaBinoculars,
  moments: FaStar,
};
// A landmark stamped's icon, by landmarkIcon's word for it
const LANDMARK_ICONS = {
  church: FaChurch,
  mosque: FaMosque,
  temple: FaGopuram,
  shrine: FaToriiGate,
  synagogue: FaSynagogue,
  castle: FaChessRook,
  bridge: FaArchway,
  water: FaWater,
  mountain: FaMountain,
  tree: FaTree,
  tower: FaMonument,
  hall: FaUniversity,
  landmark: FaLandmark,
  monument: FaMonument,
};
// The slides' titles, smaller than they were (22 Dec 2026, the user's wish: "all the header text
// can be smaller"), so most stay on one line on a phone
const SLIDE_HEADING = 'font-travel text-xl uppercase leading-tight tracking-wide text-poster-red-deep outline-none sm:text-2xl md:text-3xl';

// One slide of "Your year in travel" (YearRecapDialog), by `kind` (utils/recap/recap.js
// recapSlides): the cover, the places (their posters), the photos (a highlight from each
// country), the passport's stamps, the trips and moments, and the share card. The heading is
// the slide's name for screen readers and takes focus when the slide shows (`headingRef`).
// On the share card's slide, `closeUp` (true or false; null when a close-up would show nothing
// more than the world) is the map's choice, "Whole world" or "Close up" (`onCloseUp(on)`).
// A look back's (8 Dec 2026, utils/recap/lookBacks.js): `occasion` `{ kind: 'newYear' }` greets
// the New Year on the cover, `{ kind: 'birthday', age, name }` a birthday (the recap then the
// year since the last one); `onPlay` (null without photos) plays the slideshow of its photos,
// from the cover and the photos' slide. `stories` (the share slide's; 10 Dec 2026, job 7) are
// RecapStories' options: the year as story pictures, one a slide. The cover is RecapCover's
// (22 Dec 2026): `slides` (recapSlides' kinds) are what it lists as coming up, `onGo(index)` goes to one.
// `onShareLink` (null for those who can't open the map's sharing) opens the map's own "Share this
// map" dialog from the share slide (23 Dec 2026, the user's wish: "a button like share my map
// url"): never a link made or switched on from here, as the card promises no photos and the map's
// link shows them; the dialog is where its link is turned on, knowingly.
// `whose` (utils/map/mapOwnerWords.js): a viewer's slides are the owner's year, "New stamps in
// Riley’s passport" (2 Jan 2027, the browser test run's finding 38); null, the map's own people's.
function RecapSlide({ kind, recap, map, card, occasion = null, whose = null, closeUp = null, onCloseUp, onPlay = null, stories = null, slides = [], onGo, onShareLink = null, headingRef }) {
  const mapChoiceId = useId();
  const unit = useDistanceUnit();
  // `hidden`: for screen readers only (the share slide's), still taking focus
  // `centred`: the places', stamps' and trips' titles (22 Dec 2026, the user's wish: "center the
  // title text on this page on all screen sizes")
  const heading = (text, { hidden = false, centred = false } = {}) => (
    <h3
      ref={headingRef}
      tabIndex={-1}
      className={hidden ? 'sr-only' : `${SLIDE_HEADING}${centred ? ' text-center' : ''}`}
      data-recap-slide-heading=''
    >
      {text}
    </h3>
  );
  // The title with the line under it, closer together than the rest (22 Dec 2026, the user's
  // wish: "less gap between the 2 lines")
  const titled = (text, line, { centred = false } = {}) =>
    line ? (
      <div className={`grid gap-1${centred ? ' text-center' : ''}`} data-recap-slide-head=''>
        {heading(text)}
        {line}
      </div>
    ) : (
      heading(text, { centred })
    );
  // The cover's button, its play icon and all (22 Dec 2026, the user's wish: "make the play buttons match")
  const playButton = onPlay ? (
    <Button onClick={onPlay}>
      <FaPlay aria-hidden='true' className='self-center text-xs' />
      <span>Play the slideshow</span>
    </Button>
  ) : null;

  if (kind === 'cover') {
    return <RecapCover recap={recap} map={map} occasion={occasion} whose={whose} slides={slides} onGo={onGo} onPlay={onPlay} headingRef={headingRef} />;
  }

  if (kind === 'places') {
    const withPosters = recap.places.map((code) => ({ code, poster: postersFor(code)[0] })).filter((place) => place.poster);
    const others = recap.specialPlaces ? `, and ${count(recap.specialPlaces)} special ${word(recap.specialPlaces, 'place', 'places')}` : '';
    return (
      <div className='grid gap-3'>
        {titled(
          `${count(recap.countries)} ${word(recap.countries, 'country', 'countries')}`,
          <p>
            On {count(recap.continents)} {word(recap.continents, 'continent', 'continents')}
            {others}.
            {recap.newCountries.length ? ` New this year: ${joinNames(recap.newCountries.map(countryName))}.` : ''}
          </p>,
          { centred: true },
        )}
        {withPosters.length ? (
          <ul className='grid grid-cols-3 gap-2 sm:grid-cols-4' aria-label='Posters of the places'>
            {withPosters.slice(0, MAX_POSTERS).map(({ code, poster }) => (
              <li key={code} className='grid gap-1 text-center text-xs'>
                <PosterImage poster={poster} alt='' className='border-2 border-poster-brown' />
                <span>{countryName(code)}</span>
              </li>
            ))}
          </ul>
        ) : null}
        {withPosters.length > MAX_POSTERS ? <p className='text-sm'>And {count(withPosters.length - MAX_POSTERS)} more.</p> : null}
      </div>
    );
  }

  if (kind === 'photos') {
    const [top] = recap.topCountries;
    const videos = recap.videos ? ` and ${count(recap.videos)} ${word(recap.videos, 'video', 'videos')}` : '';
    const head = titled(
      `${count(recap.photos)} ${word(recap.photos, 'photo', 'photos')}${videos}`,
      top ? (
        <p>
          Most of them in {countryName(top.countryCode)}: {count(top.photos)}.
        </p>
      ) : null,
    );
    return (
      <div className='grid gap-3'>
        {/* "Play the slideshow": on a phone in the middle under the title and its line; on a wide
            screen at the top right, level with their middle (22 Dec 2026, the user's wishes) */}
        {playButton ? (
          <div className='grid gap-3 md:grid-cols-[minmax(0,1fr)_auto] md:items-center'>
            {head}
            <div className='grid justify-items-center' data-recap-play=''>
              {playButton}
            </div>
          </div>
        ) : (
          head
        )}
        {recap.highlights.length ? (
          <ul className='grid grid-cols-2 gap-2 sm:grid-cols-3' aria-label='A photo from each country'>
            {recap.highlights.map((photo) => (
              <li key={photo.id} className='grid gap-1 text-center text-xs'>
                <img
                  src={photo.displayUrl || photo.thumbUrl}
                  alt={photoCaption(photo) || `A photo from ${countryName(photo.countryCode)}`}
                  loading='lazy'
                  className='aspect-square w-full border-4 border-photo-white bg-photo-white object-cover shadow-paper'
                  data-recap-photo=''
                />
                <span>{countryName(photo.countryCode)}</span>
              </li>
            ))}
          </ul>
        ) : null}
      </div>
    );
  }

  // The landmarks stamped that year: by its photos, and (2 Jan 2027, the user: "so it can count
  // them") ticked "Been here" on a day in it, each once
  if (kind === 'stamps') {
    const more = recap.stamps.count - recap.stamps.landmarks.length;
    return (
      <div className='grid gap-3'>
        {titled(`${count(recap.stamps.count)} ${word(recap.stamps.count, 'landmark', 'landmarks')} stamped`, <p>New stamps in {yoursOr(whose, { lower: true })} passport, from the year’s photos and “Been here” ticks:</p>, {
          centred: true,
        })}
        {/* A slim ticket each, an icon for the kind of place on the stub (22 Dec 2026, the user's wish) */}
        <ul className='grid gap-2.5 sm:grid-cols-2' aria-label='Landmarks stamped' data-recap-stamp-list=''>
          {recap.stamps.landmarks.map((landmark, i) => {
            const icon = landmarkIcon(landmark.name, i);
            const Glyph = LANDMARK_ICONS[icon];
            return (
              <RecapListTicket
                key={landmark.id}
                picture={<Glyph />}
                name={landmark.name}
                words={countryName(landmark.countryCode)}
                data-recap-stamp={landmark.countryCode}
                data-recap-stamp-icon={icon}
              />
            );
          })}
        </ul>
        {more > 0 ? <p className='text-sm'>And {count(more)} more.</p> : null}
      </div>
    );
  }

  if (kind === 'trips') {
    const parts = [
      recap.trips.length ? `${count(recap.trips.length)} ${word(recap.trips.length, 'trip', 'trips')}` : null,
      recap.moments ? `${count(recap.moments)} ${word(recap.moments, 'moment', 'moments')}` : null,
    ].filter(Boolean);
    // The moments listed (22 Dec 2026, the user's wish: "can we add items for the moments as
    // well?"), the first few by date; the rest counted under them
    const listed = recap.momentList ?? [];
    const unlisted = recap.moments - listed.length;
    return (
      <div className='grid gap-3'>
        {heading(parts.join(' and '), { centred: true })}
        {/* A slim ticket each, a route on the stub, its dates under its name (22 Dec 2026, the user's wish) */}
        {recap.trips.length ? (
          <ul className='grid gap-2.5' aria-label='Trips' data-recap-trip-list=''>
            {recap.trips.map((trip) => (
              <RecapListTicket key={trip.id} picture={<FaRoute />} name={trip.title} words={tripDatesOf(trip) || ''} data-recap-trip={trip.id} />
            ))}
          </ul>
        ) : null}
        {/* The same tickets for the moments, its kind's picture on the stub, its date and country
            under its name */}
        {listed.length ? (
          <ul className='grid gap-2.5' aria-label='Moments' data-recap-moment-list=''>
            {listed.map((moment) => {
              const Glyph = momentKindIcon(moment.kind);
              return (
                <RecapListTicket
                  key={moment.id}
                  picture={<Glyph />}
                  name={moment.title}
                  words={[formatMomentDate(moment), countryName(moment.countryCode)].filter(Boolean).join(', ')}
                  data-recap-moment={moment.kind}
                />
              );
            })}
          </ul>
        ) : null}
        {unlisted > 0 ? (
          <p className='text-center text-sm'>
            {listed.length
              ? `And ${count(unlisted)} more on the map’s timeline.`
              : `And ${count(unlisted)} ${word(unlisted, 'moment', 'moments')} on the map’s timeline.`}
          </p>
        ) : null}
      </div>
    );
  }

  // The year in numbers (22 Dec 2026, the user's wish: "can we add a stats page with your yearly
  // travel stats?"): a slim ticket each, its picture on the stub, the number big over its word
  if (kind === 'stats') {
    return (
      <div className='grid gap-3'>
        {heading(recap.year ? `${recap.year} in numbers` : 'Your year in numbers', { centred: true })}
        <ul className='grid grid-cols-2 gap-2.5 md:grid-cols-3' aria-label='Your year in numbers' data-recap-stats=''>
          {recapStats(recap, { unit }).map((stat) => {
            const Glyph = STAT_ICONS[stat.key];
            return <RecapListTicket key={stat.key} picture={<Glyph />} name={stat.shown} words={stat.label} figure data-recap-stat={stat.key} />;
          })}
        </ul>
      </div>
    );
  }

  // The share card: its heading for screen readers only, no words over it (22 Dec 2026, the
  // user's wish), the picture and its shape on the left on a wide screen, the rest on the right
  const mapChoice =
    closeUp !== null ? (
      <fieldset className='grid gap-2' data-recap-map-choice>
        <legend className='text-sm font-semibold'>The map on the picture</legend>
        <div className='grid grid-cols-[repeat(auto-fit,minmax(9rem,max-content))] gap-x-6 gap-y-2'>
          <RadioInput
            id={`${mapChoiceId}-world`}
            name={`${mapChoiceId}-map`}
            value='world'
            checked={!closeUp}
            onChange={() => onCloseUp(false)}
            label={<span className='text-sm'>Whole world</span>}
          />
          <RadioInput
            id={`${mapChoiceId}-close`}
            name={`${mapChoiceId}-map`}
            value='close'
            checked={closeUp}
            onChange={() => onCloseUp(true)}
            label={<span className='text-sm'>Close up</span>}
          />
        </div>
      </fieldset>
    ) : null;
  return (
    // Filling the slide (one row, the heading being out of the way), so the card's picture can too
    <div className='grid grid-rows-[minmax(0,1fr)]' data-recap-share-slide=''>
      {heading(recap.year ? `Share ${yoursOr(whose, { lower: true })} ${recap.year}` : 'Share your year', { hidden: true })}
      <ShareCardPreview card={card} split options={mapChoice}>
        {/* Under Share and Save, the small blue one: the map's own link, from its sharing dialog */}
        {onShareLink ? (
          <div className='grid' data-recap-share-link=''>
            <Button quiet small onClick={onShareLink}>
              <FaLink aria-hidden='true' className='size-3.5' />
              {whose === null ? 'Share my map’s link' : 'Share this map’s link'}
            </Button>
          </div>
        ) : null}
        {stories ?<RecapStories key={stories.closeUp ? 'close' : 'world'} options={stories} shareText={card.shareText} /> : null}
      </ShareCardPreview>
    </div>
  );
}

export default RecapSlide;
