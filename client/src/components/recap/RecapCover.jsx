import React from 'react';
// Icons
import { FaChartBar, FaImages, FaMapMarkedAlt, FaPlay, FaRoute, FaShareAlt, FaStamp } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import PosterImage from '@/components/map/PosterImage';
import EntryStamp from '@/components/passport/EntryStamp';
// Utils
import { postersFor } from '@/utils/map/posterData';
import { recapSlideNumber } from '@/utils/recap/recap';
import { yoursOr } from '@/utils/map/mapOwnerWords';
// Styles
import '@/styles/stubTicket.css';

const count = (n) => Number(n || 0).toLocaleString('en-GB');
const word = (n, one, many) => (n === 1 ? one : many);
const SLIDE_WORDS = ['one', 'two', 'three', 'four', 'five', 'six'];
const LABEL = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';
const THUMB = 'grid size-14 place-items-center overflow-hidden';
// No frame round the list's pictures (22 Dec 2026, the user's wish: "remove the white borders"), rounded as the icons' boxes
const PHOTO_THUMB = `relative ${THUMB} rounded-md`;
const ICON_THUMB = `${THUMB} rounded-md border border-atlas-gold-muted bg-atlas-deep text-xl text-atlas-gold`;
// A row's punched notch, its middle on the number's stub's 2px dashed line (3rem from the right),
// cut to the half inside the ticket by its overflow-hidden
const NOTCH = 'stub-ticket-notch absolute right-[calc(3rem-1px-0.5rem)] size-4 rounded-full';
// Navy rising from the photo's foot, so the year reads over it (higher on a phone, where the words take more of it)
const FADE = 'bg-linear-to-t from-atlas-deep via-atlas-deep/75 to-transparent from-35% via-65% to-95% md:from-25% md:via-55% md:to-80%';

// A slide's icon in its gold-ruled box, where it has no picture of its own
const Icon = ({ children }) => <span className={ICON_THUMB}>{children}</span>;

const PhotoThumb = ({ photo }) => (
  <span className={PHOTO_THUMB}>
    <img src={photo.thumbUrl || photo.displayUrl} alt='' loading='lazy' className='absolute inset-0 size-full object-cover' />
  </span>
);

/** What a slide to come is called, in a few words, and its small picture, from the recap. */
function slideRow(kind, recap, whose = null) {
  const [first, second, third] = recap.highlights || [];
  if (kind === 'places') {
    const poster = recap.places.map((code) => postersFor(code)[0]).find(Boolean);
    const words = recap.countries
      ? `${count(recap.countries)} ${word(recap.countries, 'country', 'countries')} on ${count(recap.continents)} ${word(recap.continents, 'continent', 'continents')}`
      : `${count(recap.specialPlaces)} special ${word(recap.specialPlaces, 'place', 'places')}`;
    return {
      name: 'The places',
      words,
      picture: poster ? <PosterImage poster={poster} ratio='1/1' alt='' className={`${THUMB} rounded-md`} imgClassName='object-cover' /> : <Icon><FaMapMarkedAlt aria-hidden='true' /></Icon>,
    };
  }
  if (kind === 'photos') {
    const videos = recap.videos ? ` and ${count(recap.videos)} ${word(recap.videos, 'video', 'videos')}` : '';
    const photo = second || first;
    return { name: 'The photos', words: `${count(recap.photos)} ${word(recap.photos, 'photo', 'photos')}${videos}`, picture: photo ? <PhotoThumb photo={photo} /> : <Icon><FaImages aria-hidden='true' /></Icon> };
  }
  if (kind === 'stamps') {
    const [landmark] = recap.stamps.landmarks;
    return {
      name: 'The stamps',
      words: `${count(recap.stamps.count)} ${word(recap.stamps.count, 'landmark', 'landmarks')} stamped`,
      picture: landmark ? (
        <span className={`${ICON_THUMB} p-1`}>
          <EntryStamp countryCode={landmark.countryCode} status='VISITED' foot={String(recap.year ?? recap.from?.slice(0, 4) ?? '')} inkClass='text-atlas-gold' />
        </span>
      ) : (
        <Icon><FaStamp aria-hidden='true' /></Icon>
      ),
    };
  }
  if (kind === 'stats') {
    return {
      name: 'In numbers',
      words: `${yoursOr(whose)} year at a glance`,
      picture: (
        <Icon>
          <FaChartBar aria-hidden='true' />
        </Icon>
      ),
    };
  }
  if (kind === 'trips') {
    const parts = [
      recap.trips.length ? `${count(recap.trips.length)} ${word(recap.trips.length, 'trip', 'trips')}` : null,
      recap.moments ? `${count(recap.moments)} ${word(recap.moments, 'moment', 'moments')}` : null,
    ].filter(Boolean);
    const photo = third || first;
    return { name: recap.trips.length ? 'The trips' : 'The moments', words: parts.join(' and '), picture: photo ? <PhotoThumb photo={photo} /> : <Icon><FaRoute aria-hidden='true' /></Icon> };
  }
  return { name: `Share ${yoursOr(whose, { lower: true })} year`, words: 'A picture of it to post', picture: <Icon><FaShareAlt aria-hidden='true' /></Icon> };
}

/**
 * "Your year in travel"'s cover (RecapSlide's; 22 Dec 2026, the user's pick of the design lab's
 * "3’s dialog with 4’s tag": "i like the main design from number 3 ... lets add a portrait image
 * being the left hand side"). On the left the year's first highlight, a portrait photo, with the
 * year (or the occasion's greeting), a line and Play the slideshow over its foot; plain navy
 * without photos. On the right "Coming up": `slides` (recapSlides' kinds, the cover first) after
 * the cover, each with its own small picture and its number, a button to it (`onGo(index)`).
 * Under md, the list goes under the photo. The map's name has no quotes here (the user's word).
 * `whose` (utils/map/mapOwnerWords.js): a viewer's cover is the owner's year, "Riley’s year in travel"
 * (2 Jan 2027, the browser test run's finding 38); null, the map's own people's "Your".
 */
function RecapCover({ recap, map, occasion = null, whose = null, slides = [], onGo, onPlay = null, headingRef }) {
  // Our advert isn't one of the year's slides to list, nor counted in their numbers (2 Jan 2027, the
  // browser test run's finding 28: the numbers skipped the advert's); `index` is still its place to go to
  const coming = slides
    .map((kind, index) => ({ kind, index, number: recapSlideNumber(slides, index) }))
    .slice(1)
    .filter(({ number }) => number !== null);
  const photo = recap.highlights?.[0] ?? null;
  const birthday = occasion?.kind === 'birthday' ? occasion : null;
  const inSlides = coming.length ? `, in ${SLIDE_WORDS[coming.length - 1] ?? count(coming.length)} ${word(coming.length, 'slide', 'slides')}` : '';
  const words = birthday
    ? `You’re ${birthday.age}! Here’s your year since your last birthday on ${map.name}${inSlides}.`
    : occasion?.kind === 'newYear'
      ? `Here’s ${yoursOr(whose, { lower: true })} ${recap.year} in travel on ${map.name}${inSlides}.`
      : `Here’s ${recap.year} on ${map.name}${inSlides}.`;

  return (
    <div className={`grid gap-5 ${coming.length ? 'md:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)]' : ''}`} data-recap-cover=''>
      <div className={`relative grid overflow-hidden rounded-sm ${photo ? 'aspect-[3/4] md:aspect-auto' : ''}`}>
        {photo ? <img src={photo.displayUrl || photo.thumbUrl} alt='' className='absolute inset-0 size-full object-cover' data-recap-cover-photo='' /> : null}
        <div className={`relative grid justify-items-center gap-3 px-4 text-center ${photo ? `content-end pb-6 pt-28 ${FADE}` : 'content-center py-6'}`}>
          <p className={LABEL}>{occasion?.kind === 'newYear' ? 'Happy New Year!' : `${yoursOr(whose)} year in travel`}</p>
          <h3
            ref={headingRef}
            tabIndex={-1}
            className={`font-travel text-atlas-gold-bright outline-none ${birthday ? 'text-4xl leading-tight md:text-5xl' : 'text-7xl leading-none md:text-8xl'}`}
          >
            {birthday ? `Happy birthday${birthday.name ? `, ${birthday.name}` : ''}!` : recap.year}
          </h3>
          <p className='max-w-xs text-sm text-atlas-cream'>{words}</p>
          {onPlay ? (
            <Button onClick={onPlay}>
              <FaPlay aria-hidden='true' className='self-center text-xs' />
              <span>Play the slideshow</span>
            </Button>
          ) : null}
        </div>
      </div>
      {coming.length ? (
        <section className='grid content-start gap-2' aria-label='Coming up'>
          <p className={LABEL}>Coming up</p>
          <ol className='grid gap-2' data-recap-coming-up=''>
            {coming.map(({ kind, index, number }) => {
              const row = slideRow(kind, recap, whose);
              // A slim ticket each (22 Dec 2026, the user's wish: "a tiny bit more of a ticket style"),
              // as the years' and Life's One Shots' chapters: a shade lighter pointed at, its slide's
              // number on a stub at the right behind a punched perforation
              return (
                <li key={kind} className='stub-ticket stub-ticket-slim stub-ticket-link relative grid overflow-hidden'>
                  <button
                    type='button'
                    onClick={() => onGo?.(index)}
                    data-ticket-open=''
                    // The keyboard's ring inside the ticket, as it cuts off anything outside it
                    className='grid w-full cursor-pointer grid-cols-[auto_minmax(0,1fr)_3rem] gap-3 rounded-[11px] text-left text-atlas-cream focus-visible:outline-offset-[-3px]'
                    data-recap-go={kind}
                  >
                    <span className='grid items-center py-2 pl-2'>{row.picture}</span>
                    <span className='grid min-w-0 content-center py-2' data-recap-row-words=''>
                      <span className='font-semibold'>{row.name}</span>
                      <span className='text-xs text-atlas-muted'>{row.words}</span>
                    </span>
                    <span aria-hidden='true' className='grid place-items-center border-l-2 border-dashed border-atlas-gold-muted font-travel text-lg text-atlas-gold'>
                      {number}
                    </span>
                  </button>
                  {/* The perforation's punched ends, showing the slide's navy */}
                  <span aria-hidden='true' className={`${NOTCH} -top-2`} />
                  <span aria-hidden='true' className={`${NOTCH} -bottom-2`} />
                </li>
              );
            })}
          </ol>
        </section>
      ) : null}
    </div>
  );
}

export default RecapCover;
