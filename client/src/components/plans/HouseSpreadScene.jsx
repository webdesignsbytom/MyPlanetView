import React, { Suspense, lazy } from 'react';
// Styles: the deckle-edged prints and the postmarks' inks
import '@/styles/prints.css';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
// Utils
import { cityStampsFor } from '@/utils/countries/cityStamps';
import { homeShot } from '@/utils/home/homeShots';
import { mediaUrlFrom } from '@/utils/media/mediaUrl';
import { spreadEdge } from '@/utils/plans/houseSpread';

// The trip's map, with the outlines of every country, loaded on its own (the trips advert's)
const HouseTripMap = lazy(() => import('./HouseTripMap'));

/** A landmark's photo in the public bucket (landmarkPhotos/, the country ticket's landmark list's: the site's own, credited with the landmarks). */
const landmarkPhoto = (file) => ({ avif: mediaUrlFrom({ objectKey: `landmarkPhotos/${file}.avif` }), webp: mediaUrlFrom({ objectKey: `landmarkPhotos/${file}.webp` }) });

/** A travel photo on a deckle-edged print (styles/prints.css, the home page's), placed by `className`. */
function Print({ name, file, className }) {
  const photo = landmarkPhoto(file);
  return (
    <span className={`deckle-shadow absolute block ${className}`} data-spread-photo={name}>
      <span className='deckle-print hs-print block'>
        <picture className='block aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <source type='image/avif' srcSet={photo.avif} />
          <img src={photo.webp} alt='' loading='lazy' decoding='async' draggable={false} className='block size-full object-cover' />
        </picture>
      </span>
    </span>
  );
}

/** The big print the photos lie on, placed by `className`: its picture (`children`) at 3:2, as the home page's. */
function MapPrint({ className, children }) {
  return (
    <span className={`deckle-shadow absolute block ${className}`} data-spread-photo='map'>
      <span className='deckle-print hs-print block'>
        <span className='poster-look relative block aspect-[3/2] overflow-hidden bg-map-sea'>{children}</span>
      </span>
    </span>
  );
}

const STAMP = 'absolute block h-auto';
// On the navy: the gold and the green laid on flat (the postmarks' multiply blend, made for the
// cream paper, turns them near black there)
const ON_NAVY = `${STAMP} text-atlas-gold opacity-90`;
const GREEN_ON_NAVY = `${STAMP} text-poster-green opacity-90`;
const ON_PRINT = `${STAMP} z-10`;

// The own-map advert's city stamps: one for each photo's city, and Cairo on the map, each its own shape
const [ROME] = cityStampsFor('IT');
const [DELHI] = cityStampsFor('IN');
const [SYDNEY] = cityStampsFor('AU');
const [CAIRO] = cityStampsFor('EG');

/**
 * "Make a map like this of your own" (31 Dec 2026): your world map on the biggest print (the home
 * page's own picture of it, utils/home/homeShots.js 'world'; the user, 31 Dec 2026: "why did you add
 * the ugly map image instead of the nice one from my example"), the
 * Colosseum over its top corner, the Taj Mahal and the Sydney Opera House along its foot, each a
 * country coloured in on it; four postmarks and four city stamps hand-placed round them, none on a
 * photo's subject.
 */
function OwnMapScene({ size }) {
  const world = homeShot('world');
  const sizes = `${Math.round(size.width * 0.84)}px`;
  return (
    <>
      <MapPrint className='left-[8%] top-[14%] w-[84%] -rotate-1'>
        {world ? (
          <picture className='absolute inset-0 block'>
            <source type='image/avif' srcSet={world.avif} sizes={sizes} />
            <img src={world.src} srcSet={world.webp} sizes={sizes} alt='' loading='lazy' decoding='async' draggable={false} className='block size-full object-cover' data-spread-world='' />
          </picture>
        ) : null}
      </MapPrint>
      <Print name='colosseum' file='colosseum-480' className='right-0 top-0 w-[38%] rotate-[5deg]' />
      <Print name='taj-mahal' file='taj-mahal-480' className='bottom-[2%] left-0 w-[38%] rotate-3' />
      <Print name='sydney' file='sydney-opera-house-480' className='bottom-0 right-[3%] w-[38%] -rotate-3' />
      <Postmark id='hs-own-wish' top='WISH YOU' bottom='WERE HERE' waves className={`${ON_NAVY} left-[2%] top-[-3%] w-[23%] -rotate-12`} data-spread-stamp='wish' />
      <Postmark id='hs-own-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`${GREEN_ON_NAVY} left-[36%] top-[-7%] w-[17%] rotate-[8deg]`} data-spread-stamp='name' />
      <Postmark id='hs-own-stories' top='TRAVEL' bottom='STORIES' middle='compass' waves='left' className={`${ON_PRINT} postmark-blue left-[9%] top-[31%] w-[18%] -rotate-[8deg]`} data-spread-stamp='stories' />
      <Postmark id='hs-own-picture' top='PICTURE' bottom='YOUR TRAVEL' middle='globe' className={`${ON_PRINT} postmark-red left-[28%] top-[59%] w-[14%] -rotate-[10deg]`} data-spread-stamp='picture' />
      <CountryStamp id='hs-own-rome' stamp={ROME} ink='deep' rotate={8} className={`${ON_PRINT} left-[55%] top-[21%] w-[20%]`} data-spread-stamp='rome' />
      <CountryStamp id='hs-own-delhi' stamp={DELHI} ink='cream' rotate={-6} className={`${STAMP} right-[-3%] top-[40%] w-[20%]`} data-spread-stamp='delhi' />
      <CountryStamp id='hs-own-cairo' stamp={CAIRO} ink='deep' rotate={6} className={`${ON_PRINT} left-[40%] top-[43%] w-[15%]`} data-spread-stamp='cairo' />
      <CountryStamp id='hs-own-sydney' stamp={SYDNEY} ink='yellow' rotate={6} className={`${STAMP} bottom-[-4%] left-[39%] w-[20%]`} data-spread-stamp='sydney' />
    </>
  );
}

// The trip advert's city stamps: its three stops, each its own shape (none the home page's)
const [TOKYO, KYOTO_STAMP] = cityStampsFor('JP');
const KYOTO = { ...KYOTO_STAMP, place: 'KYOTO', shape: 'square' };
const HIROSHIMA = { ...KYOTO_STAMP, place: 'HIROSHIMA', shape: 'ring' };

/**
 * "Plan your next trip" (31 Dec 2026): the example trip on the biggest print, drawn as the trip
 * page's map draws it (HouseTripMap: its stops' numbered pins, names and days on the dashed route,
 * framed in the print's open part, `area`), Mount Fuji over its top corner, the Golden Pavilion in
 * Kyoto and the Itsukushima Shrine by Hiroshima along its foot; its countdown and stops stamped round
 * them. `size` is the spread's, so the map knows its print's pixels.
 */
function TripScene({ size, stops, pinScale }) {
  const edge = spreadEdge(size.width);
  const across = Math.round(size.width * 0.84 - edge * 2);
  const down = Math.round(across / 1.5);
  return (
    <>
      <MapPrint className='left-[8%] top-[14%] w-[84%] rotate-1'>
        {across > 0 ? (
          <Suspense fallback={null}>
            <HouseTripMap width={across} height={down} area={{ x: Math.round(across * 0.4), y: Math.round(down * 0.08), w: Math.round(across * 0.55), h: Math.round(down * 0.5) }} stops={stops} pinScale={pinScale} />
          </Suspense>
        ) : null}
      </MapPrint>
      <Print name='fuji' file='mount-fuji-480' className='left-0 top-0 w-[37%] -rotate-[5deg]' />
      <Print name='kyoto' file='historic-monuments-of-ancient-kyoto-480' className='bottom-0 left-[3%] w-[37%] rotate-3' />
      <Print name='itsukushima' file='itsukushima-shrine-480' className='bottom-[4%] right-0 w-[37%] -rotate-[4deg]' />
      <Postmark id='hs-trip-countdown' top='12 DAYS' bottom='TO GO' className={`${ON_NAVY} right-[1%] top-[-4%] w-[21%] rotate-[10deg]`} data-spread-stamp='countdown' />
      <Postmark id='hs-trip-voyage' top='BON' bottom='VOYAGE' middle='globe' waves='left' className={`${ON_PRINT} postmark-red left-[4%] top-[40%] w-[16%] -rotate-[10deg]`} data-spread-stamp='voyage' />
      <Postmark id='hs-trip-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`${GREEN_ON_NAVY} bottom-[-6%] left-[42%] w-[17%] rotate-[6deg]`} data-spread-stamp='name' />
      <CountryStamp id='hs-trip-tokyo' stamp={TOKYO} ink='deep' rotate={-8} className={`${ON_PRINT} left-[42%] top-[3%] w-[21%]`} data-spread-stamp='tokyo' />
      <CountryStamp id='hs-trip-kyoto' stamp={KYOTO} ink='orange' rotate={8} className={`${ON_PRINT} left-[30%] top-[60%] w-[15%]`} data-spread-stamp='kyoto' />
      <CountryStamp id='hs-trip-hiroshima' stamp={HIROSHIMA} ink='green' rotate={-6} className={`${ON_PRINT} left-[56%] top-[57%] w-[17%]`} data-spread-stamp='hiroshima' />
    </>
  );
}

/**
 * One advert's photo spread (`scene`: 'ownMap' or 'trip'), `size` pixels ({ width, height }, in its
 * shape, utils/plans/houseSpread.js), its prints' white edge to its size. Decorative.
 */
function HouseSpreadScene({ scene, size, stops = [], pinScale = 1 }) {
  return (
    <span aria-hidden='true' className='hs-spread relative block' style={{ width: size.width, height: size.height, '--hs-edge': `${spreadEdge(size.width)}px` }} data-spread={scene}>
      {scene === 'trip' ? <TripScene size={size} stops={stops} pinScale={pinScale} /> : <OwnMapScene size={size} />}
    </span>
  );
}

export default HouseSpreadScene;
