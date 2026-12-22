import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaArrowRight, FaCamera, FaGlobeEurope, FaPlane, FaStamp, FaUserFriends } from 'react-icons/fa';
// Styles: the tickets, and the deckle-edged prints and the postmarks' inks
import '@/styles/stubTicket.css';
import '@/styles/prints.css';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';
import Postmark from '@/components/common/Postmark';
import StubTicket from '@/components/common/StubTicket';
import { HERO_POSTMARK_LEFT, HERO_POSTMARK_RIGHT } from '@/components/common/PageHero';
// Utils
import { ABOUT_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { HOME_PLACES } from '@/utils/home/destinations';
import { homeShot } from '@/utils/home/homeShots';
import { projectToMap } from '@/utils/map/projection';
import { pastelFill } from '@/utils/map/visitStatus';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
import { WORLD_VIEW_BOX, worldByPastel } from '@/utils/trips/planTripWorld';
import { HERO_THINGS, HERO_WORDS } from '@/utils/heroLab/heroOptions';

// The home page's own travel photos (utils/home/destinations.js), by their place's number
const PHOTO = Object.fromEntries(HOME_PLACES.map((p) => [p.id, p]));
const photo = (id) => PHOTO[id]?.image;
const W = HERO_WORDS;
const THING_ICONS = { keep: FaCamera, share: FaUserFriends, plan: FaPlane, collect: FaStamp };

// ---- The parts every design shares --------------------------------------------------------------

/** The two buttons: the burgundy one to sign up, the navy one to how it works, one size. */
function Buttons({ centred = false }) {
  return (
    <div className={`grid gap-3 sm:grid-flow-col ${centred ? 'sm:justify-center' : 'sm:justify-start'}`}>
      <Link to={SIGN_UP_PAGE_URL} className='btn-atlas grid grid-flow-col items-center justify-center gap-2 whitespace-nowrap [--btn-size:1.15rem]'>
        {W.cta}
        <FaArrowRight aria-hidden='true' className='text-sm' />
      </Link>
      <Link to={ABOUT_PAGE_URL} className='btn-paper grid place-items-center whitespace-nowrap [--btn-size:1.15rem]'>
        {W.second}
      </Link>
    </div>
  );
}

// The title's sizes: across the page, in a column beside pictures, inside a ticket
const TITLE_SIZES = {
  large: 'text-[clamp(3rem,7.5vw,6.5rem)]',
  side: 'text-[clamp(2.75rem,5vw,4.75rem)]',
  card: 'text-[clamp(2.5rem,4.4vw,4.25rem)]',
};

/**
 * The words, in About's order (components/common/PageHero.jsx): the site's name as the kicker (between
 * gold lines in the middle, a gold line after it on the left, as the home page's sections'), the
 * title in big capitals, the gold swash, the line in bold italics, the words under it in italics,
 * then `children` (if any) and the buttons. On the page's ground in its colours (navy on the cream
 * paper, cream on the leather), the words' block and the buttons in from the page's edge as a
 * card's words are below lg (ground-inset), never a card among them; `onCard` inside a ticket, in
 * the ticket's (its gold and cream).
 */
function Words({ headingId, centred = false, size = 'large', onCard = false, children = null }) {
  const inset = onCard ? '' : 'ground-inset';
  const align = centred ? 'justify-items-center text-center' : 'justify-items-start';
  return (
    <div className={`grid gap-6 ${onCard ? '' : 'text-ground-ink'} ${align}`}>
      <div className={`grid gap-5 ${inset} ${align}`}>
        {centred ? (
          <LinedKicker line={onCard ? 'bg-atlas-gold' : 'bg-atlas-gold-muted'}>{W.kicker}</LinedKicker>
        ) : (
          <p className={`grid grid-cols-[auto_minmax(2rem,4rem)] items-center gap-3 text-sm uppercase tracking-xl ${onCard ? 'text-atlas-gold' : 'text-ground-muted'}`}>
            <span>{W.kicker}</span>
            <span aria-hidden='true' className={`h-0.5 ${onCard ? 'bg-atlas-gold' : 'bg-ground-gold'}`} />
          </p>
        )}
        <h2 id={headingId} className={`grid max-w-full gap-[0.2em] font-bold leading-none ${onCard ? '' : 'text-ground-title'} ${TITLE_SIZES[size]}`}>
          <span className='text-balance uppercase tracking-wide'>{W.title}</span>{' '}
          <span className='text-[0.42em] italic leading-tight'>{W.under}</span>
        </h2>
        <GoldSwash className={`h-4 w-48 sm:w-64 ${onCard ? 'text-atlas-gold' : 'text-ground-gold'}`} />
        <p className='max-w-3xl text-3xl font-bold italic leading-snug sm:text-4xl'>{W.tagline}</p>
        <p className={`max-w-2xl text-lg italic leading-relaxed sm:text-xl ${onCard ? 'opacity-85' : 'text-ground-muted'}`}>{W.lede}</p>
      </div>
      {children}
      <div className={`grid ${inset}`}>
        <Buttons centred={centred} />
      </div>
    </div>
  );
}

/** A home page photo on a deckle-edged print (styles/prints.css, About's), placed by `className`. */
function Print({ id, className = '', position = 'absolute' }) {
  return (
    <div className={`deckle-shadow ${position} ${className}`}>
      <div className='deckle-print deckle-print-hero'>
        <div className='aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <img src={photo(id)} alt='' loading='lazy' decoding='async' className='block size-full object-cover' />
        </div>
      </div>
    </div>
  );
}

/** One of the home page's pictures of the site (utils/home/homeShots.js) on a deckle-edged print. */
function ShotPrint({ shot, className = '' }) {
  const picture = homeShot(shot);
  if (!picture) return null;
  const sizes = '(min-width: 1024px) 50rem, 90vw';
  return (
    <div className={`deckle-shadow absolute ${className}`}>
      <div className='deckle-print deckle-print-hero'>
        <picture className='block aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <source type='image/avif' srcSet={picture.avif} sizes={sizes} />
          <img src={picture.src} srcSet={picture.webp} sizes={sizes} alt='' decoding='async' className='block size-full object-cover' />
        </picture>
      </div>
    </div>
  );
}

// A punched notch on a ticket lying on the page: it shows the page's ground (StubTicket's)
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-leather';

// ---- 1. Camera roll to map (kept) ---------------------------------------------------------------

// The world picture's box (WORLD_VIEW_BOX: x 0 to 2000, y 10 to 850): a place's spot as a share of it
const VIEW = { x: 0, y: 10, w: 2000, h: 840 };
function spotOf(lon, lat) {
  const { x, y } = projectToMap(lat, lon);
  return { left: `${((x - VIEW.x) / VIEW.w) * 100}%`, top: `${((y - VIEW.y) / VIEW.h) * 100}%` };
}

/** A photo as a print in its white frame, tilted by `tilt` (a rotate class): the camera roll's. */
function Snap({ id, className = '', tilt = '' }) {
  return (
    <span className={`grid border-[6px] border-photo-white bg-photo-white shadow-paper ${tilt} ${className}`}>
      <img src={photo(id)} alt='' loading='lazy' className='aspect-[4/3] w-full object-cover' />
    </span>
  );
}

// The heap: each photo's place in the pile (left and top as shares, width, tilt), set by hand
const HEAP = [
  ['250', 2, 4, 34, -8],
  ['804', 38, 0, 30, 6],
  ['818', 64, 8, 34, -4],
  ['512', 10, 30, 30, 10],
  ['356', 44, 26, 32, -12],
  ['764', 70, 34, 28, 7],
  ['360', 0, 58, 32, 5],
  ['410', 30, 54, 34, -6],
  ['392', 62, 62, 34, 12],
  ['840', 18, 74, 30, -10],
  ['604', 48, 78, 30, 4],
];
const SORTED = ['250', '818', '356', '764', '392', '604', '840', '036'];

function RollHero({ headingId }) {
  const land = useMemo(() => worldByPastel(), []);
  return (
    <section aria-labelledby={headingId} className='grid gap-10 rounded-2xl px-2 py-10 sm:px-6 sm:py-14'>
      <div className='grid justify-items-center gap-4 text-center'>
        <h2 id={headingId} className='max-w-4xl font-atlas text-4xl font-bold leading-tight text-ground-title sm:text-6xl'>
          Your camera roll, finally sorted by where you were.
        </h2>
        <p className='text-2xl font-bold italic text-ground-ink sm:text-3xl'>{W.tagline}</p>
        <p className='max-w-2xl text-lg'>{W.lede}</p>
        <Buttons centred />
      </div>
      <div aria-hidden='true' className='grid items-center gap-6 lg:grid-cols-[minmax(0,1fr)_auto_minmax(0,1.2fr)]'>
        <div className='grid gap-3'>
          <p className='grid grid-flow-col items-center justify-start gap-2 text-sm font-bold uppercase tracking-xl text-ground-muted'>
            <FaCamera /> Before: 4,812 photos
          </p>
          <div className='relative aspect-[5/4] w-full'>
            {HEAP.map(([id, left, top, width, tilt]) => (
              <span key={id} className='absolute' style={{ left: `${left}%`, top: `${top}%`, width: `${width}%`, transform: `rotate(${tilt}deg)` }}>
                <Snap id={id} className='border-4' />
              </span>
            ))}
          </div>
        </div>
        <FaArrowRight className='justify-self-center text-5xl text-ground-gold max-lg:rotate-90' />
        <div className='grid gap-3'>
          <p className='text-sm font-bold uppercase tracking-xl text-ground-muted'>After: one map</p>
          <div className='relative aspect-[2000/840] w-full overflow-visible rounded-xl bg-(--atlas-night) shadow-paper'>
            <svg viewBox={WORLD_VIEW_BOX} className='absolute inset-0 h-full w-full'>
              {land.map(({ pastel, d }) => (
                <path key={pastel} d={d} className={pastelFill(pastel)} />
              ))}
            </svg>
            {SORTED.map((id, i) => {
              const spot = spotOf(...PHOTO[id].point);
              return (
                <span key={id} className='absolute w-[11%] -translate-x-1/2 -translate-y-full' style={{ left: spot.left, top: spot.top }}>
                  <Snap id={id} tilt={i % 2 ? 'rotate-2' : '-rotate-2'} className='border-[3px]' />
                </span>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}

// ---- 2. About's top, made for home ---------------------------------------------------------------

// Four prints in a row as the challenges pages' tops (PageHero's four), in the order they're drawn
// so the later lie over the earlier: Fuji, Giza, Machu Picchu, then Railay over them all. On a
// phone two rows of two
const ROW_PRINTS = [
  ['392', 'left-0 top-[2%] w-[54%] -rotate-[5deg] sm:left-[1%] sm:top-[16%] sm:w-[28%] sm:-rotate-6'],
  ['818', 'left-[2%] top-[38.5%] w-[54%] rotate-[3deg] sm:left-auto sm:right-[1%] sm:top-[18%] sm:w-[28%] sm:rotate-[5deg]'],
  ['604', 'right-0 top-[44.5%] w-[54%] -rotate-[3deg] sm:left-[48%] sm:right-auto sm:top-[8%] sm:w-[28%] sm:-rotate-2'],
  ['764', 'right-0 top-[8.5%] w-[54%] rotate-[4deg] sm:left-[25%] sm:right-auto sm:top-[4%] sm:w-[28%] sm:rotate-2'],
];

function PrintsHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] justify-items-center gap-10 py-6'>
      <Words headingId={headingId} centred />
      <div aria-hidden='true' className='relative aspect-[50/47] w-full max-w-7xl sm:aspect-[3/1]'>
        {ROW_PRINTS.map(([id, place]) => (
          <Print key={id} id={id} className={place} />
        ))}
        <Postmark id='hero-prints-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${HERO_POSTMARK_LEFT}`} />
        <Postmark id='hero-prints-wish' top='WISH YOU' bottom='WERE HERE' waves className={`postmark-red ${HERO_POSTMARK_RIGHT}`} />
        <CountryStamp id='hero-prints-jp' code='JP' ink='green' rotate={-10} className='stamp-cream-in-dark absolute left-[22%] top-[-3%] block h-auto w-[26%] sm:left-[12%] sm:top-[3%] sm:w-[12%]' />
        <CountryStamp id='hero-prints-pe' code='PE' ink='orange' rotate={7} className='stamp-cream-in-dark absolute bottom-[-2%] left-1/2 block h-auto w-[26%] -translate-x-1/2 sm:bottom-[-4%] sm:left-[58%] sm:w-[12%]' />
      </div>
    </section>
  );
}

// ---- 3. Words beside your map --------------------------------------------------------------------

/** The four things it does, on a navy ticket as the home page's sections list theirs. */
function ThingsTicket() {
  return (
    <div className='stub-ticket relative grid w-full max-w-xl px-7 py-6'>
      <ul className='grid gap-3'>
        {HERO_THINGS.map((thing) => {
          const Icon = THING_ICONS[thing.id];
          return (
            <li key={thing.id} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
              <span aria-hidden='true' className='grid size-10 place-items-center rounded-full border-2 border-atlas-gold text-atlas-gold'>
                <Icon />
              </span>
              <span className='leading-snug'>
                <strong className='font-bold'>{thing.name}:</strong> {thing.line.charAt(0).toLowerCase() + thing.line.slice(1)}
              </span>
            </li>
          );
        })}
      </ul>
      <span aria-hidden='true' className={`${NOTCH} -left-2.5 top-1/2 -translate-y-1/2`} />
      <span aria-hidden='true' className={`${NOTCH} -right-2.5 top-1/2 -translate-y-1/2`} />
    </div>
  );
}

function ProductHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-6 lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]'>
      <Words headingId={headingId} size='side'>
        <ThingsTicket />
      </Words>
      {/* As the home page's sections lay their pictures (components/home/HomeShots.jsx): the bigger
          print at the top, the smaller over its lower corner, a postmark and a country stamp */}
      <div aria-hidden='true' className='relative aspect-[4/3] w-full'>
        <ShotPrint shot='world' className='left-0 top-[3%] w-[88%] -rotate-2' />
        <Print id='392' className='bottom-[2%] right-0 w-[46%] rotate-3' />
        <Postmark id='hero-product-stories' top='TRAVEL' bottom='STORIES' waves className='postmark-red absolute -top-5 right-[8%] block h-auto w-[24%] rotate-12' />
        <CountryStamp id='hero-product-jp' code='JP' ink='green' rotate={-8} className='stamp-cream-in-dark absolute bottom-[-4%] left-[30%] block h-auto w-[26%]' />
      </div>
    </section>
  );
}

// ---- 4. One big ticket ------------------------------------------------------------------------------

function TicketHero({ headingId }) {
  return (
    <StubTicket as='section' aria-labelledby={headingId} icon={FaGlobeEurope} number={1}>
      <div className='grid grid-cols-[minmax(0,1fr)] items-center gap-10 py-2 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,0.9fr)] lg:py-6'>
        <Words headingId={headingId} size='card' onCard />
        <div aria-hidden='true' className='relative aspect-[5/4] w-full'>
          <Print id='764' className='left-0 top-[4%] w-[72%] -rotate-3' />
          <Print id='392' className='bottom-[4%] right-0 w-[64%] rotate-3' />
          <Postmark id='hero-ticket-wish' top='WISH YOU' bottom='WERE HERE' waves className='postmark-red absolute left-[50%] top-[1%] block h-auto w-[30%] rotate-6' />
        </div>
      </div>
    </StubTicket>
  );
}

// ---- 5. Photos either side ------------------------------------------------------------------------

function FrameHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-10 py-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,40rem)_minmax(0,1fr)]'>
      <div aria-hidden='true' className='relative hidden aspect-[3/4] lg:block'>
        <Print id='250' className='left-0 top-[6%] w-[90%] -rotate-6' />
        <Print id='818' className='bottom-[10%] right-0 w-[86%] rotate-3' />
        <Postmark id='hero-frame-name' top='MY PLANET' bottom='VIEW' middle='mountains' className='postmark-brown absolute bottom-[2%] left-[2%] block h-auto w-[36%] -rotate-12' />
        <CountryStamp id='hero-frame-fr' code='FR' ink='green' rotate={-10} className='stamp-cream-in-dark absolute right-[2%] top-0 block h-auto w-[38%]' />
      </div>
      <Words headingId={headingId} centred size='side' />
      <div aria-hidden='true' className='relative hidden aspect-[3/4] lg:block'>
        <Print id='392' className='right-0 top-[2%] w-[90%] rotate-6' />
        <Print id='764' className='bottom-[12%] left-0 w-[86%] -rotate-3' />
        <Postmark id='hero-frame-wish' top='WISH YOU' bottom='WERE HERE' waves className='postmark-red absolute right-0 top-[38%] block h-auto w-[44%] rotate-6' />
        <CountryStamp id='hero-frame-th' code='TH' ink='orange' rotate={8} className='stamp-cream-in-dark absolute bottom-[4%] right-[8%] block h-auto w-[38%]' />
      </div>
      {/* On a phone the four in two rows under the words */}
      <div aria-hidden='true' className='relative aspect-[50/47] w-full lg:hidden'>
        {ROW_PRINTS.map(([id, place]) => (
          <Print key={id} id={id} className={place} />
        ))}
      </div>
    </section>
  );
}

// ---- 6. Four tickets beside the words -------------------------------------------------------------

/** One thing it does on a slim ticket, the kind the site's lists use: its stamp and number on the stub, its name and line, a photo. */
function ThingTicket({ thing, number }) {
  const Icon = THING_ICONS[thing.id];
  return (
    <li className='stub-ticket stub-ticket-slim relative grid grid-cols-[5rem_minmax(0,1fr)_auto] items-center sm:grid-cols-[6rem_minmax(0,1fr)_auto]'>
      <span aria-hidden='true' className='stub-ticket-stub relative grid content-center justify-items-center gap-1.5 self-stretch rounded-l-[12px] border-r-2 border-dashed px-2 py-4'>
        <span className='grid size-12 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-xl text-atlas-gold'>
          <Icon />
        </span>
        <span className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>No. {String(number).padStart(2, '0')}</span>
        <span className={`${NOTCH} -right-2.5 -top-2.5`} />
        <span className={`${NOTCH} -bottom-2.5 -right-2.5`} />
      </span>
      <span className='grid gap-1 px-5 py-4'>
        <h3 className='text-xl font-bold uppercase tracking-wide sm:text-2xl'>{thing.name}</h3>
        <span className='leading-snug opacity-90'>{thing.line}</span>
      </span>
      <span aria-hidden='true' className='hidden py-3 pr-5 sm:block'>
        <img src={photo(thing.photo)} alt='' loading='lazy' className={`block aspect-[4/3] w-32 rotate-2 border-4 object-cover shadow-paper ${PHOTO_FRAME}`} />
      </span>
    </li>
  );
}

function ListHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]'>
      <Words headingId={headingId} size='side' />
      <ul className='grid gap-4'>
        {HERO_THINGS.map((thing, i) => (
          <ThingTicket key={thing.id} thing={thing} number={i + 1} />
        ))}
      </ul>
    </section>
  );
}

// ---- 7. Your map, with photos round it ------------------------------------------------------------

function StampedHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] justify-items-center gap-10 py-6'>
      <Words headingId={headingId} centred />
      <div aria-hidden='true' className='relative aspect-[4/3] w-full max-w-5xl sm:aspect-[16/9]'>
        <ShotPrint shot='world' className='left-[14%] top-[3%] w-[72%] -rotate-1' />
        <Print id='250' className='left-0 top-0 w-[27%] -rotate-6' />
        <Print id='392' className='right-0 top-[3%] w-[27%] rotate-6' />
        <Print id='604' className='bottom-[3%] left-[2%] w-[27%] rotate-3' />
        <Print id='764' className='bottom-0 right-[2%] w-[27%] -rotate-3' />
        <Postmark id='hero-stamped-wish' top='WISH YOU' bottom='WERE HERE' waves className='postmark-red absolute left-[40%] top-[-3%] block h-auto w-[18%] rotate-6' />
        <CountryStamp id='hero-stamped-fr' code='FR' ink='green' rotate={-8} className='stamp-cream-in-dark absolute bottom-[-4%] left-[42%] block h-auto w-[15%]' />
      </div>
    </section>
  );
}

// The heroes, by their design's id (utils/heroLab/heroOptions.js HERO_DESIGNS)
const LAB_HEROES = {
  roll: RollHero,
  prints: PrintsHero,
  product: ProductHero,
  ticket: TicketHero,
  frame: FrameHero,
  list: ListHero,
  stamped: StampedHero,
};

/** Dev only (the hero lab): one of the home page's top's designs, `design` its id; its heading `headingId`. */
export default function LabHero({ design, headingId }) {
  const Hero = LAB_HEROES[design] || RollHero;
  return <Hero headingId={headingId} />;
}
