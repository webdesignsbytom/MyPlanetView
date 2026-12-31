import React, { Suspense, lazy } from 'react';
// Styles: the deckle-edged prints and the postmarks' inks
import '@/styles/prints.css';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
// Utils
import { cityStampsFor } from '@/utils/countries/cityStamps';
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

/** The big print the photos lie on, placed by `className`: its picture (`children`) at 2:1. */
function MapPrint({ className, children }) {
  return (
    <span className={`deckle-shadow absolute block ${className}`} data-spread-photo='map'>
      <span className='deckle-print hs-print block'>
        <span className='poster-look relative block aspect-[2/1] overflow-hidden bg-map-sea'>{children}</span>
      </span>
    </span>
  );
}

// The example map's countries been to, by colour (the own-map advert's: the home page's world
// pictures, scripts/generate-home-world.mjs, and Mexico, the advert's own lavender)
const WORLD_GROUPS = [1, 2, 3, 4, 5, 6, 7];

/** Your world map, drawn as the map page draws it: its sea, the land, the countries been to in their colours, every edge. */
function WorldMap() {
  return (
    <>
      <span className='hs-world hs-world-land' />
      {WORLD_GROUPS.map((group) => (
        <span key={group} className={`hs-world hs-world-visit-${group}`} data-spread-visited={group} />
      ))}
      <span className='hs-world hs-world-edges' />
    </>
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
 * "Make a map like this of your own" (31 Dec 2026): your world map on the biggest print, the
 * Colosseum over its top corner, the Taj Mahal and the Sydney Opera House along its foot, each a
 * country coloured in on it; four postmarks and four city stamps hand-placed round them, none on a
 * photo's subject.
 */
function OwnMapScene() {
  return (
    <>
      <MapPrint className='left-[6%] top-[17%] w-[88%] -rotate-1'>
        <WorldMap />
      </MapPrint>
      <Print name='colosseum' file='colosseum-480' className='right-0 top-0 w-[38%] rotate-[5deg]' />
      <Print name='taj-mahal' file='taj-mahal-480' className='bottom-[2%] left-0 w-[38%] rotate-3' />
      <Print name='sydney' file='sydney-opera-house-480' className='bottom-0 right-[3%] w-[38%] -rotate-3' />
      <Postmark id='hs-own-wish' top='WISH YOU' bottom='WERE HERE' waves className={`${ON_NAVY} left-[1%] top-0 w-[22%] -rotate-12`} data-spread-stamp='wish' />
      <Postmark id='hs-own-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`${GREEN_ON_NAVY} left-[37%] top-[-5%] w-[17%] rotate-[8deg]`} data-spread-stamp='name' />
      <Postmark id='hs-own-stories' top='TRAVEL' bottom='STORIES' middle='compass' waves='left' className={`${ON_PRINT} postmark-blue left-[7%] top-[34%] w-[18%] -rotate-[8deg]`} data-spread-stamp='stories' />
      <Postmark id='hs-own-picture' top='PICTURE' bottom='YOUR TRAVEL' middle='globe' className={`${ON_PRINT} postmark-red left-[27%] top-[57%] w-[13%] -rotate-[10deg]`} data-spread-stamp='picture' />
      <CountryStamp id='hs-own-rome' stamp={ROME} ink='deep' rotate={8} className={`${ON_PRINT} left-[57%] top-[25%] w-[15%]`} data-spread-stamp='rome' />
      <CountryStamp id='hs-own-delhi' stamp={DELHI} ink='cream' rotate={-6} className={`${STAMP} right-[-4%] top-[40%] w-[18%]`} data-spread-stamp='delhi' />
      <CountryStamp id='hs-own-cairo' stamp={CAIRO} ink='deep' rotate={6} className={`${ON_PRINT} left-[47%] top-[47%] w-[12%]`} data-spread-stamp='cairo' />
      <CountryStamp id='hs-own-sydney' stamp={SYDNEY} ink='yellow' rotate={6} className={`${STAMP} bottom-[-5%] left-[40%] w-[17%]`} data-spread-stamp='sydney' />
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
  const across = Math.round(size.width * 0.88 - edge * 2);
  const down = Math.round(across / 2);
  return (
    <>
      <MapPrint className='left-[6%] top-[17%] w-[88%] rotate-1'>
        {across > 0 ? (
          <Suspense fallback={null}>
            <HouseTripMap width={across} height={down} area={{ x: Math.round(across * 0.36), y: Math.round(down * 0.06), w: Math.round(across * 0.6), h: Math.round(down * 0.52) }} stops={stops} pinScale={pinScale} />
          </Suspense>
        ) : null}
      </MapPrint>
      <Print name='fuji' file='mount-fuji-480' className='left-0 top-0 w-[37%] -rotate-[5deg]' />
      <Print name='kyoto' file='historic-monuments-of-ancient-kyoto-480' className='bottom-0 left-[3%] w-[37%] rotate-3' />
      <Print name='itsukushima' file='itsukushima-shrine-480' className='bottom-[4%] right-0 w-[37%] -rotate-[4deg]' />
      <Postmark id='hs-trip-countdown' top='12 DAYS' bottom='TO GO' className={`${ON_NAVY} right-[1%] top-[-3%] w-[20%] rotate-[10deg]`} data-spread-stamp='countdown' />
      <Postmark id='hs-trip-voyage' top='BON' bottom='VOYAGE' middle='globe' waves='left' className={`${ON_PRINT} postmark-red left-[2%] top-[40%] w-[15%] -rotate-[10deg]`} data-spread-stamp='voyage' />
      <Postmark id='hs-trip-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`${GREEN_ON_NAVY} bottom-[-5%] left-[41%] w-[17%] rotate-[6deg]`} data-spread-stamp='name' />
      <CountryStamp id='hs-trip-tokyo' stamp={TOKYO} ink='deep' rotate={-8} className={`${ON_PRINT} left-[40%] top-[9%] w-[18%]`} data-spread-stamp='tokyo' />
      <CountryStamp id='hs-trip-kyoto' stamp={KYOTO} ink='orange' rotate={8} className={`${ON_PRINT} left-[30%] top-[57%] w-[12%]`} data-spread-stamp='kyoto' />
      <CountryStamp id='hs-trip-hiroshima' stamp={HIROSHIMA} ink='green' rotate={-6} className={`${ON_PRINT} left-[57%] top-[55%] w-[15%]`} data-spread-stamp='hiroshima' />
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
      {scene === 'trip' ? <TripScene size={size} stops={stops} pinScale={pinScale} /> : <OwnMapScene />}
    </span>
  );
}

export default HouseSpreadScene;
