import React from 'react';
// Utils
import { homeShot } from '@/utils/home/homeShots';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import { cityStampsFor } from '@/utils/countries/cityStamps';
// Styles: the deckle-edged prints and the postmarks' inks
import '@/styles/prints.css';

// The prints' widths in the browser, for choosing a copy: the bigger one most of its column, the
// smaller about half of it; most of a phone's width
const SIZES = { large: '(min-width: 1024px) 40rem, 88vw', small: '(min-width: 1024px) 24rem, 52vw' };

// Where each print lies in the pair's box, and its tilt: the bigger at the top, the smaller over
// its lower corner; `flip` mirrors them (the pictures on the row's left)
const PLACES = {
  large: { plain: 'left-0 top-0 w-[86%] -rotate-2', flipped: 'right-0 top-0 w-[86%] rotate-2' },
  small: { plain: 'bottom-0 right-0 w-[50%] rotate-3', flipped: 'bottom-0 left-0 w-[50%] -rotate-3' },
};
// The postmark on the bigger print's outer top corner; a row's own `postmark.place` moves its own
const POSTMARK = { plain: 'right-[10%] -top-6 rotate-12', flipped: 'left-[10%] -top-6 -rotate-12' };
// The country stamp under the bigger print, over the smaller one's inner bottom corner, half on the
// page (so in the cream ink in dark mode, .stamp-cream-in-dark), and its tilt
const STAMP = { plain: { place: 'left-[30%] bottom-[-5%]', rotate: -8 }, flipped: { place: 'right-[30%] bottom-[-5%]', rotate: 8 } };

/**
 * One picture of the site on a deckle-edged print, as a page's hero lays its photos (PrintsHero),
 * with what it shows as its alt words, as it shows a feature. Fetched as it nears the screen.
 */
export function HomePrint({ shot, size = 'large', className = '', tilt = '' }) {
  const picture = homeShot(shot.key);
  if (!picture) return null;
  return (
    // Its rows never stretched: in the gallery a neighbour's caption on two lines made the row
    // taller, and the print grew a gap under its picture (21 Dec 2026, the user's report)
    <figure className={`deckle-shadow m-0 grid content-start gap-4 ${className}`} data-home-shot={shot.key}>
      <div className={`deckle-print deckle-print-hero ${tilt}`}>
        <picture className='block aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <source type='image/avif' srcSet={picture.avif} sizes={SIZES[size]} />
          <img src={picture.src} srcSet={picture.webp} sizes={SIZES[size]} alt={shot.alt} width={1200} height={800} loading='lazy' decoding='async' className='block size-full object-cover' />
        </picture>
      </div>
      {shot.caption ? <figcaption className='text-center font-semibold leading-snug'>{shot.caption}</figcaption> : null}
    </figure>
  );
}

/**
 * A feature's two pictures of the site (21 Dec 2026, the user's wish: "lots of images to show off
 * features"): the first bigger, the second over its lower corner, tilted apart, and a postmark on
 * the first's top corner (`postmark`: Postmark's `top`, `bottom`, `middle`, `waves` and its `ink`,
 * styles/prints.css postmark-<ink>, and a `place` of its own if its picture needs one), and a country stamp under them where they show a country
 * (`stamp`: CountryStamp's `code` and `ink`; 22 Dec 2026). `extras` are more stamps where the user
 * placed them (24 Dec 2026): a city's (`city`: its `code`, `place` and a `shape` if it wants one)
 * or a postmark (`top`, `bottom`, `middle`), each with its `ink`, its own `place` (its position
 * and width) and a `rotate`. `flip` lays them the other way round.
 */
// A city's stamp (utils/countries/cityStamps.js) by its place, in a shape of the row's own if it
// gives one; a place the country's two stamps don't have takes the first's look with its name
function cityStamp({ code, place, shape }) {
  const stamps = cityStampsFor(code);
  const found = stamps.find((item) => item.place === place) ?? stamps[0];
  return found ? { ...found, place, ...(shape ? { shape } : {}) } : null;
}

function HomeShots({ name, shots, postmark = null, stamp = null, extras = [], flip = false }) {
  const side = flip ? 'flipped' : 'plain';
  const [large, small] = shots;
  return (
    <div className='relative aspect-[4/3] w-full max-w-3xl justify-self-center' data-home-shots={name}>
      {large ? <HomePrint shot={large} size='large' className={`absolute ${PLACES.large[side]}`} /> : null}
      {small ? <HomePrint shot={small} size='small' className={`absolute ${PLACES.small[side]}`} /> : null}
      {postmark ? (
        <span aria-hidden='true' className={`absolute block w-[24%] ${postmark.place ?? POSTMARK[side]}`}>
          <Postmark
            id={`home-${name}-postmark`}
            top={postmark.top}
            bottom={postmark.bottom}
            middle={postmark.middle}
            waves={postmark.waves}
            className={`postmark-${postmark.ink} block h-auto w-full`}
            data-home-postmark={name}
          />
        </span>
      ) : null}
      {stamp ? (
        <CountryStamp
          id={`home-${name}-stamp`}
          code={stamp.code}
          ink={stamp.ink}
          rotate={STAMP[side].rotate}
          className={`stamp-cream-in-dark absolute block h-auto w-[32%] ${STAMP[side].place}`}
          data-home-country-stamp={stamp.code}
        />
      ) : null}
      {extras.map((mark, index) =>
        mark.city ? (
          <CountryStamp
            key={`${mark.city.code}-${mark.city.place}`}
            id={`home-${name}-city-${index + 1}`}
            stamp={cityStamp(mark.city)}
            ink={mark.ink}
            rotate={mark.rotate ?? 0}
            className={`stamp-cream-in-dark absolute block h-auto ${mark.place}`}
            data-home-city-stamp={mark.city.place}
          />
        ) : (
          <span key={`${mark.top}-${mark.bottom}`} aria-hidden='true' className={`absolute block ${mark.place}`}>
            <Postmark
              id={`home-${name}-postmark-${index + 1}`}
              top={mark.top}
              bottom={mark.bottom}
              middle={mark.middle}
              waves={mark.waves}
              className={`postmark-${mark.ink} block h-auto w-full`}
              data-home-extra-postmark={`${name}-${index + 1}`}
            />
          </span>
        ),
      )}
    </div>
  );
}

export default HomeShots;
