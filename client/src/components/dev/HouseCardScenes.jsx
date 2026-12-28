import React, { useEffect, useState } from 'react';
// Icons
import { FaCheck, FaFileArchive, FaGlobeAmericas, FaPlay, FaQuestion, FaStar, FaTrophy } from 'react-icons/fa';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import PostageStamp from '@/components/scrapbook/art/PostageStamp';
import ShopPreview from '@/components/shop/ShopPreview';
// Utils
import { catalogueProduct } from '@/hooks/useShopCatalogue';
import { productPicture } from '@/utils/shop/shopDrawing';
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
// Pictures: public domain and CC0 photos only (assets/seed-photos/README.md, the demo map's
// showcase-photos/places/SOURCES.md), and the site's own art
import louvre from '@/assets/dev/houseCardPhotos/louvre.webp';
import colosseum from '@/assets/dev/houseCardPhotos/colosseum.webp';
import alhambra from '@/assets/dev/houseCardPhotos/alhambra.webp';
import montSaintMichel from '@/assets/dev/houseCardPhotos/mont-saint-michel.webp';
import goldenGate from '@/assets/dev/houseCardPhotos/golden-gate-bridge.webp';
import santorini from '@/assets/dev/houseCardPhotos/santorini.webp';
import mapSample from '@/assets/shop/map-sample.webp';
import eiffelModel from '@/assets/map/landmarkModels/eiffel-tower-320.webp';
import greatWallModel from '@/assets/map/landmarkModels/great-wall-320.webp';
import machuPicchuModel from '@/assets/map/landmarkModels/machu-picchu-320.webp';
import tajMahalModel from '@/assets/map/landmarkModels/taj-mahal-320.webp';
import '@/styles/scrapbook.css';

// The pictures of our own adverts (utils/plans/houseCards.js; 29 Dec 2026, the user: "just create
// a dev page and make them there so we can take a proper photo"): one 480 px square scene each,
// photographed by images/src/tools/house-card-pictures.mjs (`[data-house-scene]`). Each says what
// its advert sells at a glance, as the card shows it about 100 px across: one bold subject, no
// small print, no bits of the site's pages. The words are the card's, never baked in, except a
// number or a word on a stamp.

const NAVY = 'bg-linear-to-br from-atlas-panel to-atlas-deep';
const PAPER = 'bg-paper-cream';

/** A scene's square, `data-house-scene` its card's key. */
function Scene({ id, tone = NAVY, children }) {
  return (
    <div data-house-scene={id} className={`relative size-[480px] overflow-hidden ${tone}`}>
      {children}
    </div>
  );
}

/** A photo print in a white border, tilted, at `className`'s place and size. */
function Print({ src, className = '', tilt = 'rotate-0' }) {
  return (
    <span className={`absolute grid border-[10px] border-b-[28px] border-photo-white bg-photo-white shadow-lift ${tilt} ${className}`}>
      <img src={src} alt='' className='h-full w-full object-cover' />
    </span>
  );
}

/** A gold ring stamp with a big word or number and a small line under it. */
function GoldSeal({ big, small, className = '', tilt = '-rotate-12' }) {
  return (
    <span className={`absolute grid size-40 place-items-center rounded-full border-[6px] border-double border-atlas-gold bg-atlas-deep/80 text-center text-atlas-gold shadow-lift ${tilt} ${className}`}>
      <span className='grid gap-1'>
        <span className='font-atlas text-5xl font-bold leading-none'>{big}</span>
        {small ? <span className='text-xs font-semibold uppercase tracking-widest'>{small}</span> : null}
      </span>
    </span>
  );
}

/** A dashed flight path from bottom left to top right, a plane at its end. */
function FlightPath({ className = '' }) {
  return (
    <span className={`absolute text-atlas-gold ${className}`}>
      <svg viewBox='0 0 200 120' className='h-full w-full' fill='none' aria-hidden='true'>
        <path d='M4 116 C 60 20, 130 10, 186 26' stroke='currentColor' strokeWidth='4' strokeDasharray='10 9' strokeLinecap='round' />
      </svg>
      <PlaneArrow className='absolute -right-3 -top-1 size-10 -rotate-12' />
    </span>
  );
}

/** A shop product wearing `photo`, as the shop page draws it, filling its box. */
function ProductShot({ catalogue, productKey, photo, orientation = 'portrait', className = '' }) {
  const [image, setImage] = useState(null);
  useEffect(() => {
    let live = true;
    productPicture(photo)
      .then((loaded) => live && setImage(loaded))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [photo]);
  const product = SHOP_PRODUCTS.find((p) => p.key === productKey);
  const variant = product.variants[0];
  const printFile = catalogueProduct(catalogue, productKey)?.variants?.find((v) => v.id === variant.id)?.printFile ?? null;
  return (
    <span className={`absolute ${className}`}>
      <ShopPreview source={image} product={product} variant={variant} printFile={printFile} orientation={orientation} layout={product.layouts ? 'wrap' : null} label='' fill />
    </span>
  );
}

/** A shop scene: the product big on a white wall, the photo it's made from beside it, a flight between. */
function ShopScene({ id, catalogue, productKey, photo, orientation }) {
  return (
    <Scene id={id} tone='bg-photo-white'>
      <ProductShot catalogue={catalogue} productKey={productKey} photo={photo} orientation={orientation} className='inset-y-2 -right-6 left-24' />
      <Print src={photo} tilt='-rotate-6' className='bottom-8 left-5 h-36 w-32' />
      <FlightPath className='bottom-44 left-14 h-24 w-36' />
    </Scene>
  );
}

/** A ticket in the pricing page's look: navy, a gold edge, its class's name. */
function Ticket({ title, className = '', children }) {
  return (
    <span className={`absolute grid content-start gap-3 rounded-2xl border-2 border-atlas-gold-muted bg-atlas-panel p-6 text-atlas-cream shadow-lift ${className}`}>
      <span className='text-xs uppercase tracking-[0.3em] text-atlas-gold-muted'>Boarding pass</span>
      <span className='font-atlas text-4xl font-bold uppercase text-atlas-title'>{title}</span>
      {children}
    </span>
  );
}

/** One month on the yearly scene's calendar, stamped "Free" for the months a year saves. */
function Month({ name, free }) {
  return (
    <span className='relative grid h-20 place-items-center rounded-md border-2 border-atlas-gold-muted bg-atlas-cream font-atlas text-lg font-bold uppercase text-atlas-deep'>
      {name}
      {free ? (
        <span className='absolute inset-1 grid -rotate-12 place-items-center rounded-full border-4 border-double border-poster-green text-sm font-bold uppercase tracking-wider text-poster-green'>
          Free
        </span>
      ) : null}
    </span>
  );
}

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/** A line on the bucket list scene, ticked or not. */
function ListLine({ done, children }) {
  return (
    <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 border-b-2 border-dashed border-poster-brown/40 pb-3 font-atlas text-xl text-poster-ink'>
      <span className={`grid size-8 place-items-center rounded-md border-2 border-poster-ink ${done ? 'bg-poster-green text-photo-white' : 'bg-photo-white'}`}>{done ? <FaCheck /> : null}</span>
      <span className={done ? 'line-through decoration-2 opacity-70' : ''}>{children}</span>
    </span>
  );
}

/** A strip of tape holding a print on the scrapbook scene. */
function Tape({ className = '' }) {
  return <span className={`absolute h-7 w-24 bg-photo-white/70 shadow-lift-sm ${className}`} />;
}

/** Every advert's scene, by its card's key, given the shop's catalogue (for the products' print files). */
function scenesFor(catalogue) {
  return {
    shopPoster: <ShopScene id='shopPoster' catalogue={catalogue} productKey='poster' photo={colosseum} />,
    shopFramed: <ShopScene id='shopFramed' catalogue={catalogue} productKey='framed-poster' photo={alhambra} />,
    shopCanvas: <ShopScene id='shopCanvas' catalogue={catalogue} productKey='canvas' photo={louvre} />,
    shopMug: <ShopScene id='shopMug' catalogue={catalogue} productKey='mug' photo={goldenGate} />,
    shopPostcard: <ShopScene id='shopPostcard' catalogue={catalogue} productKey='postcard' photo={santorini} orientation='landscape' />,
    gift: (
      <Scene id='gift'>
        <span className='absolute inset-x-12 top-24 grid h-64 -rotate-3 place-items-center rounded-2xl border-2 border-atlas-gold bg-atlas-raised shadow-lift'>
          <span className='absolute inset-y-0 left-28 w-10 bg-atlas-gold' />
          <span className='absolute inset-x-0 top-24 h-10 bg-atlas-gold' />
          <span className='absolute left-[5.5rem] top-[4.5rem] size-16 -rotate-45 rounded-full border-[10px] border-atlas-gold-bright' />
          <span className='absolute left-[8.5rem] top-[4.5rem] size-16 rotate-45 rounded-full border-[10px] border-atlas-gold-bright' />
          <span className='absolute bottom-8 right-8 grid justify-items-end font-atlas text-atlas-title'>
            <span className='text-6xl font-bold leading-none'>1 year</span>
            <span className='text-lg uppercase tracking-[0.3em] text-atlas-gold'>of travel</span>
          </span>
        </span>
        <FaStar className='absolute right-14 top-12 size-8 text-atlas-gold' />
        <FaStar className='absolute bottom-16 left-12 size-6 text-atlas-gold-muted' />
      </Scene>
    ),
    founding: (
      <Scene id='founding'>
        <Print src={montSaintMichel} tilt='rotate-6' className='right-6 top-10 h-52 w-64' />
        <Print src={santorini} tilt='-rotate-6' className='bottom-14 right-24 h-44 w-56' />
        <GoldSeal big='25%' small='off' className='left-8 top-28 size-52' />
        <span className='absolute left-10 top-8 grid gap-1 text-atlas-gold'>
          <span className='font-atlas text-2xl font-bold uppercase tracking-wider'>Founding</span>
          <span className='text-sm uppercase tracking-[0.3em] text-atlas-gold-muted'>member</span>
        </span>
      </Scene>
    ),
    business: (
      <Scene id='business'>
        <Print src={louvre} tilt='-rotate-12' className='left-8 top-20 h-48 w-60' />
        <Print src={alhambra} tilt='rotate-3' className='left-36 top-10 h-60 w-48' />
        <Print src={montSaintMichel} tilt='rotate-12' className='bottom-10 left-16 h-44 w-60' />
        <GoldSeal big='200' small='photos a country' className='bottom-10 right-8 size-44' />
      </Scene>
    ),
    firstClass: (
      <Scene id='firstClass'>
        <span className='absolute inset-x-8 top-20 grid h-60 border-[10px] border-photo-white bg-photo-white shadow-lift'>
          <img src={goldenGate} alt='' className='h-full w-full object-cover' />
          <span className='absolute inset-0 grid place-items-center'>
            <span className='grid size-24 place-items-center rounded-full bg-atlas-deep/80 text-4xl text-atlas-gold shadow-lift'>
              <FaPlay className='translate-x-1' />
            </span>
          </span>
          <span className='absolute inset-x-4 bottom-3 h-2 rounded-full bg-photo-white/60'>
            <span className='block h-full w-2/5 rounded-full bg-atlas-gold' />
          </span>
        </span>
        <span className='absolute bottom-12 left-10 font-atlas text-4xl font-bold uppercase tracking-wide text-atlas-title'>First Class</span>
        <FaStar className='absolute bottom-14 right-12 size-8 text-atlas-gold' />
      </Scene>
    ),
    yearly: (
      <Scene id='yearly'>
        <span className='absolute inset-8 grid grid-cols-4 gap-3 content-center'>
          {MONTHS.map((name, i) => (
            <Month key={name} name={name} free={i >= 8} />
          ))}
        </span>
      </Scene>
    ),
    trial: (
      <Scene id='trial'>
        <Ticket title='Try it' className='left-10 top-16 h-72 w-80 -rotate-3'>
          <span className='font-atlas text-7xl font-bold leading-none text-atlas-gold'>30</span>
          <span className='text-lg uppercase tracking-[0.3em]'>days</span>
        </Ticket>
        <GoldSeal big='Free' small='trial' className='bottom-10 right-8 size-44' tilt='rotate-12' />
      </Scene>
    ),
    ownMap: (
      <Scene id='ownMap'>
        <img src={mapSample} alt='' className='absolute inset-0 h-full w-full scale-125 object-cover' />
        <Print src={santorini} tilt='-rotate-6' className='left-8 top-10 h-36 w-44' />
        <Print src={colosseum} tilt='rotate-6' className='bottom-10 right-10 h-48 w-36' />
        <FlightPath className='left-40 top-40 h-28 w-44' />
      </Scene>
    ),
    dailyGame: (
      <Scene id='dailyGame'>
        <span className='absolute bottom-0 left-4 size-80 rounded-full bg-atlas-raised/60' />
        <img src={eiffelModel} alt='' className='absolute bottom-6 left-2 size-80 object-contain' />
        <span className='absolute right-10 top-12 grid size-40 place-items-center rounded-full border-[6px] border-double border-atlas-gold text-7xl text-atlas-gold shadow-lift'>
          <FaQuestion />
        </span>
      </Scene>
    ),
    compare: (
      <Scene id='compare'>
        <span className='absolute left-6 top-24 grid h-60 w-48 -rotate-6 overflow-hidden rounded-xl border-4 border-photo-white shadow-lift'>
          <img src={mapSample} alt='' className='h-full w-full object-cover object-left' />
        </span>
        <span className='absolute right-6 top-24 grid h-60 w-48 rotate-6 overflow-hidden rounded-xl border-4 border-photo-white shadow-lift'>
          <img src={mapSample} alt='' className='h-full w-full object-cover object-right' />
        </span>
        <span className='absolute left-1/2 top-44 grid size-28 -translate-x-1/2 place-items-center rounded-full border-[6px] border-double border-atlas-gold bg-atlas-deep font-atlas text-5xl font-bold text-atlas-gold shadow-lift'>
          vs
        </span>
      </Scene>
    ),
    challenges: (
      <Scene id='challenges'>
        <FaTrophy className='absolute left-1/2 top-16 size-60 -translate-x-1/2 text-atlas-gold drop-shadow-xl' />
        <span className='absolute bottom-8 left-8 w-24 -rotate-12'>
          <PostageStamp code='FR' loading='eager' />
        </span>
        <span className='absolute bottom-6 left-1/2 w-24 -translate-x-1/2 rotate-3'>
          <PostageStamp code='JP' loading='eager' />
        </span>
        <span className='absolute bottom-8 right-8 w-24 rotate-12'>
          <PostageStamp code='BR' loading='eager' />
        </span>
      </Scene>
    ),
    passport: (
      <Scene id='passport'>
        <span className='absolute left-12 top-10 grid h-96 w-72 -rotate-6 content-center justify-items-center gap-6 rounded-r-2xl rounded-l-md border-2 border-atlas-gold-muted bg-atlas-night text-atlas-gold shadow-lift'>
          <span className='font-atlas text-3xl font-bold uppercase tracking-[0.25em]'>Passport</span>
          <FaGlobeAmericas className='size-28' />
          <span className='text-sm uppercase tracking-[0.3em] text-atlas-gold-muted'>My Planet View</span>
        </span>
        <span className='absolute right-6 top-14 w-28 rotate-12'>
          <PostageStamp code='IT' loading='eager' />
        </span>
        <span className='absolute bottom-10 right-10 w-28 -rotate-6'>
          <PostageStamp code='PE' loading='eager' />
        </span>
      </Scene>
    ),
    bucketList: (
      <Scene id='bucketList'>
        <span className='absolute left-8 top-10 grid w-80 -rotate-2 content-start gap-4 rounded-lg bg-paper-cream p-7 shadow-lift'>
          <span className='font-atlas text-3xl font-bold text-poster-ink'>One day…</span>
          <ListLine done>See the Taj Mahal</ListLine>
          <ListLine done>Walk the Great Wall</ListLine>
          <ListLine>Climb Machu Picchu</ListLine>
        </span>
        <img src={machuPicchuModel} alt='' className='absolute -bottom-4 -right-4 size-52 object-contain' />
        <img src={tajMahalModel} alt='' className='absolute right-2 top-4 size-32 object-contain' />
      </Scene>
    ),
    scrapbook: (
      <Scene id='scrapbook' tone={PAPER}>
        <Print src={louvre} tilt='-rotate-6' className='left-8 top-10 h-40 w-52' />
        <Tape className='left-24 top-6 -rotate-6' />
        <Print src={santorini} tilt='rotate-6' className='right-8 top-28 h-40 w-52' />
        <Tape className='right-24 top-24 rotate-12' />
        <Print src={alhambra} tilt='-rotate-3' className='bottom-8 left-20 h-44 w-36' />
        <Tape className='bottom-48 left-24 rotate-3' />
        <span className='absolute bottom-10 right-12 w-28 rotate-6'>
          <PostageStamp code='ES' loading='eager' />
        </span>
      </Scene>
    ),
    trips: (
      <Scene id='trips'>
        <img src={mapSample} alt='' className='absolute inset-0 h-full w-full scale-150 object-cover opacity-80' />
        <FlightPath className='left-12 top-32 h-48 w-80' />
        <span className='absolute bottom-10 left-8 grid gap-1 rounded-xl border-2 border-atlas-gold bg-atlas-deep/90 px-5 py-3 text-atlas-gold shadow-lift'>
          <span className='font-atlas text-5xl font-bold leading-none'>12</span>
          <span className='text-sm uppercase tracking-[0.3em]'>days to go</span>
        </span>
        <img src={greatWallModel} alt='' className='absolute right-4 top-6 size-36 object-contain' />
      </Scene>
    ),
    import: (
      <Scene id='import'>
        <span className='absolute left-8 top-28 grid size-36 place-items-center rounded-2xl border-2 border-atlas-gold-muted bg-atlas-raised text-7xl text-atlas-cream shadow-lift'>
          <FaFileArchive />
        </span>
        <Print src={santorini} tilt='-rotate-6' className='bottom-12 left-6 h-28 w-36' />
        <FlightPath className='left-36 top-20 h-28 w-40' />
        <span className='absolute right-8 top-40 grid h-56 w-52 rotate-3 overflow-hidden rounded-xl border-4 border-photo-white shadow-lift'>
          <img src={mapSample} alt='' className='h-full w-full object-cover' />
        </span>
      </Scene>
    ),
  };
}

/** The scene of the advert `id` (a card's key, or 'founding'), or nothing for one it doesn't know. */
function HouseCardScene({ id, catalogue }) {
  return scenesFor(catalogue)[id] ?? null;
}

export default HouseCardScene;
