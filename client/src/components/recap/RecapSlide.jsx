import React, { useId } from 'react';
// Components
import Button from '@/components/common/Button';
import PosterImage from '@/components/map/PosterImage';
import ShareCardPreview from '@/components/shareCard/ShareCardPreview';
import RecapStories from './RecapStories';
import RadioInput from '@/components/ui/RadioInput';
// Utils
import { countryName } from '@/utils/map/countries';
import { postersFor } from '@/utils/map/posterData';
import { joinNames } from '@/utils/map/travellerNames';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { photoCaption } from '@/utils/photos/photoCaption';

const count = (n) => Number(n || 0).toLocaleString('en-GB');
const word = (n, one, many) => (n === 1 ? one : many);
const MAX_POSTERS = 8;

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
// RecapStories' options: the year as story pictures, one a slide.
function RecapSlide({ kind, recap, map, card, occasion = null, closeUp = null, onCloseUp, onPlay = null, stories = null, headingRef }) {
  const mapChoiceId = useId();
  const heading = (text) => (
    <h3 ref={headingRef} tabIndex={-1} className='font-travel text-3xl uppercase leading-tight tracking-wide text-poster-red-deep outline-none sm:text-4xl'>
      {text}
    </h3>
  );
  const playButton = onPlay ? <Button onClick={onPlay}>Play the slideshow</Button> : null;

  if (kind === 'cover' && occasion?.kind === 'birthday') {
    return (
      <div className='grid justify-items-center gap-3 py-6 text-center'>
        <p className='font-semibold uppercase tracking-widest text-poster-brown'>Your year in travel</p>
        <h3 ref={headingRef} tabIndex={-1} className='font-travel text-5xl leading-none text-poster-red-deep outline-none sm:text-6xl'>
          Happy birthday{occasion.name ? `, ${occasion.name}` : ''}!
        </h3>
        <p className='max-w-md'>
          You’re {occasion.age}! Here’s your year since your last birthday on “{map.name}”: the places, the photos and the stamps.
        </p>
        {playButton}
      </div>
    );
  }

  if (kind === 'cover') {
    return (
      <div className='grid justify-items-center gap-3 py-6 text-center'>
        <p className='font-semibold uppercase tracking-widest text-poster-brown'>{occasion?.kind === 'newYear' ? 'Happy New Year!' : 'Your year in travel'}</p>
        <h3 ref={headingRef} tabIndex={-1} className='font-travel text-7xl leading-none text-poster-red-deep outline-none sm:text-8xl'>
          {recap.year}
        </h3>
        <p className='max-w-md'>
          {occasion?.kind === 'newYear' ? `Here’s your ${recap.year} in travel` : `Here’s ${recap.year}`} on “{map.name}”: the places, the photos and the stamps.
        </p>
        {playButton}
      </div>
    );
  }

  if (kind === 'places') {
    const withPosters = recap.places.map((code) => ({ code, poster: postersFor(code)[0] })).filter((place) => place.poster);
    const others = recap.specialPlaces ? `, and ${count(recap.specialPlaces)} special ${word(recap.specialPlaces, 'place', 'places')}` : '';
    return (
      <div className='grid gap-3'>
        {heading(`${count(recap.countries)} ${word(recap.countries, 'country', 'countries')}`)}
        <p>
          On {count(recap.continents)} {word(recap.continents, 'continent', 'continents')}
          {others}.
          {recap.newCountries.length ? ` New this year: ${joinNames(recap.newCountries.map(countryName))}.` : ''}
        </p>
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
    return (
      <div className='grid gap-3'>
        {heading(`${count(recap.photos)} ${word(recap.photos, 'photo', 'photos')}${videos}`)}
        {top ? (
          <p>
            Most of them in {countryName(top.countryCode)}: {count(top.photos)}.
          </p>
        ) : null}
        {playButton ? <div className='grid justify-items-start'>{playButton}</div> : null}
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

  if (kind === 'stamps') {
    const more = recap.stamps.count - recap.stamps.landmarks.length;
    return (
      <div className='grid gap-3'>
        {heading(`${count(recap.stamps.count)} ${word(recap.stamps.count, 'landmark', 'landmarks')} stamped`)}
        <p>New stamps in your passport, from the year’s photos:</p>
        <ul className='grid gap-1 sm:grid-cols-2'>
          {recap.stamps.landmarks.map((landmark) => (
            <li key={landmark.id} className='border-b border-dashed border-poster-brown/50 py-1'>
              <span className='font-medium'>{landmark.name}</span>
              <span className='text-sm opacity-80'>, {countryName(landmark.countryCode)}</span>
            </li>
          ))}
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
    return (
      <div className='grid gap-3'>
        {heading(parts.join(' and '))}
        {recap.trips.length ? (
          <ul className='grid gap-1'>
            {recap.trips.map((trip) => (
              <li key={trip.id} className='border-b border-dashed border-poster-brown/50 py-1'>
                <span className='font-medium'>{trip.title}</span>
                {tripDatesOf(trip) ? <span className='text-sm opacity-80'>, {tripDatesOf(trip)}</span> : null}
              </li>
            ))}
          </ul>
        ) : null}
        {recap.moments ? (
          <p>
            And {count(recap.moments)} {word(recap.moments, 'moment', 'moments')} on the map’s timeline.
          </p>
        ) : null}
      </div>
    );
  }

  // The share card
  return (
    <div className='grid gap-3'>
      {heading(recap.year ? `Share your ${recap.year}` : 'Share your year')}
      <p className='text-sm'>A picture of your year for Instagram, WhatsApp or anywhere you like: the places and counts, never your photos.</p>
      {closeUp !== null ? (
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
      ) : null}
      <ShareCardPreview card={card} />
      {stories ? <RecapStories key={stories.closeUp ? 'close' : 'world'} options={stories} shareText={card.shareText} /> : null}
    </div>
  );
}

export default RecapSlide;
