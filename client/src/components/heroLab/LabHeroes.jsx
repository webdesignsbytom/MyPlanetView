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
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import { HERO_POSTMARK_LEFT, HERO_POSTMARK_RIGHT } from '@/components/common/PageHero';
// The leather's grain, for the navy half of "Navy and paper" (the lab's frame lays it on the others)
import leatherTile from '@/assets/site/dark-leather.png';
// Utils
import { ABOUT_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { cityStampsFor } from '@/utils/countries/cityStamps';
import { HOME_PLACES } from '@/utils/home/destinations';
import { homeShot } from '@/utils/home/homeShots';
import { projectToMap } from '@/utils/map/projection';
import { pastelFill } from '@/utils/map/visitStatus';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
import { WORLD_VIEW_BOX, worldByPastel } from '@/utils/trips/planTripWorld';
import { HERO_THINGS, HERO_WORDS, NAVY_BAND } from '@/utils/heroLab/heroOptions';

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
  side: 'text-[clamp(2.75rem,4.4vw,4.5rem)]',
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
function Words({ headingId, centred = false, size = 'large', onCard = false, lede = true, buttons = true, children = null }) {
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
        <h2 id={headingId} className={`grid max-w-full gap-[0.2em] font-bold leading-none ${onCard ? 'text-atlas-title' : 'text-ground-title'} ${TITLE_SIZES[size]}`}>
          <span className='text-balance uppercase tracking-wide'>{W.title}</span>{' '}
          <span className='text-[0.42em] italic leading-tight'>{W.under}</span>
        </h2>
        <GoldSwash className={`h-4 w-48 sm:w-64 ${onCard ? 'text-atlas-gold' : 'text-ground-gold'}`} />
        <p className='max-w-3xl text-3xl font-bold italic leading-snug sm:text-4xl'>{W.tagline}</p>
        {lede ? <p className={`max-w-2xl text-lg italic leading-relaxed sm:text-xl ${onCard ? 'opacity-85' : 'text-ground-muted'}`}>{W.lede}</p> : null}
      </div>
      {children}
      {buttons ? (
        <div className={`grid ${inset}`}>
          <Buttons centred={centred} />
        </div>
      ) : null}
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
function ShotPrint({ shot, className = '', position = 'absolute' }) {
  const picture = homeShot(shot);
  if (!picture) return null;
  const sizes = '(min-width: 1024px) 50rem, 90vw';
  return (
    <div className={`deckle-shadow ${position} ${className}`}>
      <div className='deckle-print deckle-print-hero'>
        <picture className='block aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <source type='image/avif' srcSet={picture.avif} sizes={sizes} />
          <img src={picture.src} srcSet={picture.webp} sizes={sizes} alt='' decoding='async' className='block size-full object-cover' />
        </picture>
      </div>
    </div>
  );
}

/**
 * A country stamp over the prints, placed by `className`: in its `ink` on the paper (the cream ink in
 * dark mode, as About's), in the cream ink always on the navy (`navy`), where green or orange vanish.
 */
function Stamp({ navy = false, ink, className = '', ...rest }) {
  return <CountryStamp ink={navy ? 'cream' : ink} className={`absolute block h-auto ${navy ? '' : 'stamp-cream-in-dark'} ${className}`} {...rest} />;
}

/** A postmark over the prints, placed by `className`: in its `ink` on the paper, gold on the navy (`navy`). */
function Mark({ navy = false, ink = 'red', className = '', ...rest }) {
  return <Postmark className={`absolute block h-auto ${navy ? 'text-atlas-gold opacity-90' : `postmark-${ink}`} ${className}`} {...rest} />;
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

// The stamps and postmarks' ids are the hero's heading's with their own name on the end, as a blue
// copy of a design is on the same page as the design
function PrintsHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] justify-items-center gap-10 py-6'>
      <Words headingId={headingId} centred />
      <div aria-hidden='true' className='relative aspect-[50/47] w-full max-w-7xl sm:aspect-[3/1]'>
        {ROW_PRINTS.map(([id, place]) => (
          <Print key={id} id={id} className={place} />
        ))}
        <Mark navy={navy} ink='brown' id={`${headingId}-name`} top='MY PLANET' bottom='VIEW' middle='mountains' className={HERO_POSTMARK_LEFT} />
        <Mark navy={navy} id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className={HERO_POSTMARK_RIGHT} />
        <Stamp navy={navy} id={`${headingId}-jp`} code='JP' ink='green' rotate={-10} className='left-[22%] top-[-3%] w-[26%] sm:left-[12%] sm:top-[3%] sm:w-[12%]' />
        <Stamp navy={navy} id={`${headingId}-pe`} code='PE' ink='orange' rotate={7} className='bottom-[-2%] left-1/2 w-[26%] -translate-x-1/2 sm:bottom-[-4%] sm:left-[58%] sm:w-[12%]' />
      </div>
    </section>
  );
}

// ---- 3. Words beside your map --------------------------------------------------------------------

/**
 * The four things it does, each with its icon in a gold ring: on a navy ticket as the home page's
 * sections list theirs, or straight on the navy (`navy`), where a navy ticket wouldn't show.
 */
function ThingsTicket({ navy = false }) {
  const list = (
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
  );
  if (navy) return <div className='ground-inset grid w-full max-w-xl'>{list}</div>;
  return (
    <div className='stub-ticket relative grid w-full max-w-xl px-7 py-6'>
      {list}
      <span aria-hidden='true' className={`${NOTCH} -left-2.5 top-1/2 -translate-y-1/2`} />
      <span aria-hidden='true' className={`${NOTCH} -right-2.5 top-1/2 -translate-y-1/2`} />
    </div>
  );
}

/** The map print with Fuji over its lower corner, as the home page's sections lay their pictures; `flip` mirrors it. */
function MapWithPhoto({ headingId, navy = false, flip = false }) {
  return (
    <div aria-hidden='true' className='relative aspect-[4/3] w-full'>
      <ShotPrint shot='world' className={`top-[3%] w-[88%] ${flip ? 'right-0 rotate-2' : 'left-0 -rotate-2'}`} />
      <Print id='392' className={`bottom-[2%] w-[46%] ${flip ? 'left-0 -rotate-3' : 'right-0 rotate-3'}`} />
      <Mark navy={navy} id={`${headingId}-stories`} top='TRAVEL' bottom='STORIES' waves className={`-top-5 w-[24%] ${flip ? 'left-[8%] -rotate-12' : 'right-[8%] rotate-12'}`} />
      <Stamp navy={navy} id={`${headingId}-jp`} code='JP' ink='green' rotate={flip ? 8 : -8} className={`bottom-[-4%] w-[26%] ${flip ? 'right-[30%]' : 'left-[30%]'}`} />
    </div>
  );
}

function ProductHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-6 lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]'>
      <Words headingId={headingId} size='side'>
        <ThingsTicket navy={navy} />
      </Words>
      <MapWithPhoto headingId={headingId} navy={navy} />
    </section>
  );
}

// ---- 10. Your map on the left --------------------------------------------------------------------

function MirrorHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-6 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,0.95fr)]'>
      <div className='max-lg:order-2'>
        <MapWithPhoto headingId={headingId} navy={navy} flip />
      </div>
      <Words headingId={headingId} size='side'>
        <ThingsTicket navy={navy} />
      </Words>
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

function FrameHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-10 py-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,40rem)_minmax(0,1fr)]'>
      <div aria-hidden='true' className='relative hidden aspect-[3/4] lg:block'>
        <Print id='250' className='left-0 top-[6%] w-[90%] -rotate-6' />
        <Print id='818' className='bottom-[10%] right-0 w-[86%] rotate-3' />
        <Mark navy={navy} ink='brown' id={`${headingId}-name`} top='MY PLANET' bottom='VIEW' middle='mountains' className='bottom-[2%] left-[2%] w-[36%] -rotate-12' />
        <Stamp navy={navy} id={`${headingId}-fr`} code='FR' ink='green' rotate={-10} className='right-[2%] top-0 w-[38%]' />
      </div>
      <Words headingId={headingId} centred size='side' />
      <div aria-hidden='true' className='relative hidden aspect-[3/4] lg:block'>
        <Print id='392' className='right-0 top-[2%] w-[90%] rotate-6' />
        <Print id='764' className='bottom-[12%] left-0 w-[86%] -rotate-3' />
        <Mark navy={navy} id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='right-0 top-[38%] w-[44%] rotate-6' />
        <Stamp navy={navy} id={`${headingId}-th`} code='TH' ink='orange' rotate={8} className='bottom-[4%] right-[8%] w-[38%]' />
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

function StampedHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] justify-items-center gap-10 py-6'>
      <Words headingId={headingId} centred />
      <div aria-hidden='true' className='relative aspect-[4/3] w-full max-w-5xl sm:aspect-[16/9]'>
        <ShotPrint shot='world' className='left-[14%] top-[3%] w-[72%] -rotate-1' />
        <Print id='250' className='left-0 top-0 w-[27%] -rotate-6' />
        <Print id='392' className='right-0 top-[3%] w-[27%] rotate-6' />
        <Print id='604' className='bottom-[3%] left-[2%] w-[27%] rotate-3' />
        <Print id='764' className='bottom-0 right-[2%] w-[27%] -rotate-3' />
        <Mark navy={navy} id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='left-[40%] top-[-3%] w-[18%] rotate-6' />
        <Stamp navy={navy} id={`${headingId}-fr`} code='FR' ink='green' rotate={-8} className='bottom-[-4%] left-[42%] w-[15%]' />
      </div>
    </section>
  );
}

// ---- 8. Prints fanned out -------------------------------------------------------------------------

// Five prints fanned like a hand of cards, drawn outside in so the world map in the middle lies on
// top: the outer two lowest and most tilted, the next two higher, the map highest and straight.
// On a phone the four photos in a tighter fan with the map over their feet
const FAN_PRINTS = [
  ['250', 'left-0 top-[30%] w-[40%] -rotate-[14deg] sm:top-[22%] sm:w-[26%] sm:-rotate-[12deg]'],
  ['764', 'right-0 top-[30%] w-[40%] rotate-[14deg] sm:top-[22%] sm:w-[26%] sm:rotate-[12deg]'],
  ['818', 'left-[8%] top-[10%] w-[42%] -rotate-[7deg] sm:left-[14%] sm:top-[8%] sm:w-[27%] sm:-rotate-6'],
  ['604', 'right-[8%] top-[10%] w-[42%] rotate-[7deg] sm:right-[14%] sm:top-[8%] sm:w-[27%] sm:rotate-6'],
];

function FanHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] justify-items-center gap-10 py-6'>
      <Words headingId={headingId} centred />
      <div aria-hidden='true' className='relative aspect-[5/4] w-full max-w-6xl sm:aspect-[5/2]'>
        {FAN_PRINTS.map(([id, place]) => (
          <Print key={id} id={id} className={place} />
        ))}
        <ShotPrint shot='world' className='left-[19%] top-[36%] w-[62%] sm:left-[31%] sm:top-0 sm:w-[38%]' />
        <Mark navy={navy} id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='right-[6%] top-0 w-[24%] rotate-12 sm:right-[14%] sm:top-[-2%] sm:w-[12%]' />
        <Mark navy={navy} ink='brown' id={`${headingId}-name`} top='MY PLANET' bottom='VIEW' middle='mountains' className='bottom-0 left-[2%] w-[20%] -rotate-12 sm:bottom-[12%] sm:left-[9%] sm:w-[10%]' />
        <Stamp navy={navy} id={`${headingId}-pe`} code='PE' ink='orange' rotate={-6} className='bottom-[-4%] right-[4%] w-[26%] sm:bottom-[12%] sm:right-[10%] sm:w-[12%]' />
      </div>
    </section>
  );
}

// ---- 9. Words beside a collage --------------------------------------------------------------------

function CollageHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-6 lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]'>
      <Words headingId={headingId} size='side' />
      {/* The map with a photo over three of its corners, as 7 lays them; the fourth for a postmark */}
      <div aria-hidden='true' className='relative aspect-[5/4] w-full'>
        <ShotPrint shot='world' className='left-[8%] top-[14%] w-[84%] -rotate-1' />
        <Print id='392' className='right-0 top-0 w-[40%] rotate-6' />
        <Print id='604' className='bottom-[3%] left-0 w-[40%] rotate-3' />
        <Print id='764' className='bottom-0 right-[3%] w-[40%] -rotate-3' />
        <Mark navy={navy} id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='left-[3%] top-[4%] w-[26%] -rotate-12' />
        <Stamp navy={navy} id={`${headingId}-th`} code='TH' ink='orange' rotate={8} className='bottom-[-4%] left-[38%] w-[24%]' />
      </div>
    </section>
  );
}

// ---- 26. 17's collage over 21's faint world, stamped all round ---------------------------------------

// The collage's stamps, as the daily landmark's top mixes them (components/daily/DailyHero.jsx):
// four postmarks and four city stamps, each city one of a place in the photos (Japan for Fuji, Peru
// for Machu Picchu, Thailand for Railay), each its own shape and size. Those on the navy are in the
// cream and gold the navy keeps; those pressed on a photo or the map keep their colour
const KYOTO = { ...cityStampsFor('JP')[1], shape: 'triangle' };
const CUSCO = { ...cityStampsFor('PE')[1], shape: 'rectangle' };
const CHIANG_MAI = { ...cityStampsFor('TH')[1], shape: 'octagon' };
const ON_PHOTO = 'absolute z-10 block h-auto';

/**
 * 21's world, faint behind the whole top: across its middle, or (`top`) from its very top edge, under
 * the site's bar, out over the lab's frame's padding (the hero wrapper's in HeroLabPage.jsx)
 */
// The land's edges, the same width at any size (30 and 31: 24 Dec 2026, the user's wish, "a dark
// outline around the map and one with a light but faded outline")
const WORLD_EDGES = {
  dark: 'stroke-(--atlas-deep) opacity-90',
  light: 'stroke-ground-ink opacity-25',
};

// The land's fill: faintly lighter than the navy, or (32: 24 Dec 2026, the user's wish, "have the
// countries a little darker. the light outline makes it a bit too bright") a shade darker than it
const WORLD_FILLS = {
  faint: 'fill-ground-ink opacity-[0.08]',
  dark: 'fill-(--atlas-deep) opacity-40',
};

function FaintWorld({ top = false, edge = null, fill = 'faint' }) {
  const land = useMemo(() => worldByPastel().map(({ d }) => d).join(' '), []);
  const place = top ? '-inset-x-4 -top-10 sm:-inset-x-8 lg:-top-14' : 'inset-x-0 top-1/2 -translate-y-1/2';
  return (
    <div aria-hidden='true' className={`absolute aspect-[2000/840] ${place}`}>
      <svg viewBox={WORLD_VIEW_BOX} className='absolute inset-0 size-full'>
        <path d={land} className={WORLD_FILLS[fill]} />
        {edge ? <path d={land} vectorEffect='non-scaling-stroke' className={`fill-none stroke-[1.25] ${WORLD_EDGES[edge]}`} /> : null}
      </svg>
    </div>
  );
}

// ---- 27 and 28. 26 with tickets, its world from the top --------------------------------------------

// A slim ticket, the site's (styles/stubTicket.css stub-ticket-slim): a short word in capitals on its
// stub behind a punched perforation, then its words. In the site's navy (`look` 'navy'), or the cream
// its cards take on the leather in dark mode ('cream'); never a burgundy stub (24 Dec 2026, the
// user's word: "dont like the red"). Built from the tokens here, so it keeps its colour in both modes,
// as the navy it stands on does. Its notches show the navy
const TICKET_LOOKS = {
  navy: {
    card: 'border-atlas-gold-muted bg-linear-to-b from-(--atlas-raised) to-(--atlas-deep) text-atlas-cream outline-atlas-gold-muted/70',
    stub: 'border-atlas-gold-muted/80 bg-linear-to-b from-(--atlas-raised) to-transparent text-atlas-gold',
    name: 'text-atlas-title',
    small: 'text-atlas-gold',
  },
  cream: {
    card: 'atlas-tokens-cream border-atlas-gold-muted bg-linear-to-br from-(--atlas-paper) to-(--cream-shade) text-atlas-deep outline-atlas-gold-muted/80',
    stub: 'border-atlas-gold-muted bg-linear-to-b from-atlas-gold/20 to-transparent text-(--cream-gold)',
    name: 'text-atlas-deep',
    small: 'text-(--cream-gold)',
  },
};
// The stub narrower on a phone, so the burgundy button fits beside it
const TICKET_NOTCH = 'absolute left-[calc(4.5rem-0.5rem-1px)] sm:left-[calc(6rem-0.5rem-1px)] size-4 rounded-full border border-atlas-gold-muted bg-(--atlas-night)';
const TICKET_TILTS = ['-rotate-1', 'rotate-1 sm:translate-x-4', '-rotate-[0.5deg]'];
const TICKET_SMALL = 'text-2xs font-semibold uppercase tracking-xl';

function SlimTicket({ stub, look, tilt = '', children }) {
  return (
    <li className={`relative grid min-h-16 grid-cols-[4.5rem_minmax(0,1fr)] overflow-hidden rounded-xl border shadow-paper outline-1 outline-offset-[-5px] outline-dashed sm:grid-cols-[6rem_minmax(0,1fr)] ${look.card} ${tilt}`}>
      <span aria-hidden='true' className={`grid place-items-center border-r-2 border-dashed px-1 text-base font-bold uppercase tracking-wide sm:px-2 sm:text-lg sm:tracking-wider ${look.stub}`}>
        {stub}
      </span>
      <div className='grid content-center justify-items-start gap-1.5 px-3 py-3 sm:px-4'>{children}</div>
      <span aria-hidden='true' className={`${TICKET_NOTCH} -top-2`} />
      <span aria-hidden='true' className={`${TICKET_NOTCH} -bottom-2`} />
    </li>
  );
}

// 27's little things, each on its ticket: what the words under the title said, in pieces
const LITTLE_TICKETS = [
  { stub: 'Sort', name: 'Every photo on its country and trip', small: 'Matched to its landmarks' },
  { stub: 'Share', name: 'Privately, with the people you choose', small: 'A whole map or one trip' },
  { stub: 'Free', name: 'Free to start', small: 'Nothing to install' },
];

function LittleTickets({ look }) {
  return (
    <ul className='grid w-full max-w-md gap-3'>
      {LITTLE_TICKETS.map(({ stub, name, small }, i) => (
        <SlimTicket key={stub} stub={stub} look={look} tilt={TICKET_TILTS[i]}>
          <span className={`font-bold leading-snug ${look.name}`}>{name}</span>
          <span className={`${TICKET_SMALL} ${look.small}`}>{small}</span>
        </SlimTicket>
      ))}
    </ul>
  );
}

// 28's and 29's buttons, each on a ticket of its own, the same size (one --btn-size)
function ButtonTickets({ look }) {
  return (
    <ul className='grid w-full max-w-md gap-3'>
      <SlimTicket stub='Start' look={look} tilt={TICKET_TILTS[0]}>
        <span className={`${TICKET_SMALL} ${look.small}`}>Economy class · free</span>
        <Link to={SIGN_UP_PAGE_URL} className='btn-atlas grid grid-flow-col items-center justify-center gap-2 whitespace-nowrap [--btn-size:1.15rem]'>
          {W.cta}
          {/* No room for the arrow beside the stub on a phone */}
          <FaArrowRight aria-hidden='true' className='text-sm max-sm:hidden' />
        </Link>
      </SlimTicket>
      <SlimTicket stub='Tour' look={look} tilt={TICKET_TILTS[1]}>
        <span className={`${TICKET_SMALL} ${look.small}`}>What it keeps · how it shares</span>
        <Link to={ABOUT_PAGE_URL} className='btn-paper grid place-items-center whitespace-nowrap [--btn-size:1.15rem]'>
          {W.second}
        </Link>
      </SlimTicket>
    </ul>
  );
}

function CollageAtlasHero({ headingId, tickets = null, look = 'navy', edge = null, fill = 'faint' }) {
  return (
    <section aria-labelledby={headingId} className='relative grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-10 lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]'>
      <FaintWorld top={Boolean(tickets)} edge={edge} fill={fill} />
      <div className='relative grid'>
        {tickets === 'little' ? (
          <Words headingId={headingId} size='side' lede={false}>
            <LittleTickets look={TICKET_LOOKS[look]} />
          </Words>
        ) : tickets === 'buttons' ? (
          <Words headingId={headingId} size='side' buttons={false}>
            <ButtonTickets look={TICKET_LOOKS[look]} />
          </Words>
        ) : (
          <Words headingId={headingId} size='side' />
        )}
      </div>
      <div aria-hidden='true' className='relative aspect-[5/4] w-full'>
        <ShotPrint shot='world' className='left-[8%] top-[14%] w-[84%] -rotate-1' />
        <Print id='392' className='right-0 top-0 w-[40%] rotate-6' />
        <Print id='604' className='bottom-[3%] left-0 w-[40%] rotate-3' />
        <Print id='764' className='bottom-0 right-[3%] w-[40%] -rotate-3' />
        {/* On the navy: gold postmarks, cream stamps */}
        <Mark navy id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='left-[1%] top-[2%] w-[24%] -rotate-12' />
        <Mark navy ink='brown' id={`${headingId}-name`} top='MY PLANET' bottom='VIEW' middle='mountains' className='bottom-[-6%] left-[36%] w-[20%] rotate-6' />
        <Stamp navy id={`${headingId}-jp`} code='JP' rotate={-6} className='left-[38%] top-[-8%] w-[21%]' />
        <Stamp navy id={`${headingId}-th`} stamp={CHIANG_MAI} rotate={8} className='right-[-6%] top-[40%] w-[17%]' />
        {/* Pressed on the photos and the map: in their own colours */}
        <Postmark id={`${headingId}-picture`} top='PICTURE' bottom='YOUR TRAVEL' middle='globe' className={`${ON_PHOTO} postmark-red rotate-12 ${tickets ? 'right-[-1%] top-[22%] w-[14%]' : 'right-[3%] top-[17%] w-[15%]'}`} />
        <Postmark id={`${headingId}-stories`} top='TRAVEL' bottom='STORIES' middle='compass' waves='left' className={`${ON_PHOTO} postmark-blue left-[12%] top-[36%] w-[22%] -rotate-6`} />
        {/* 26's Cusco hangs off Machu Picchu onto the navy, where its green is lost; 27's and 28's
            sit on its print's far corner and the map's sea */}
        {tickets ? (
          <CountryStamp id={`${headingId}-cusco`} stamp={CUSCO} ink='orange' rotate={8} className={`${ON_PHOTO} left-[27%] top-[57%] w-[17%]`} />
        ) : (
          <CountryStamp id={`${headingId}-cusco`} stamp={CUSCO} ink='green' rotate={-8} className={`${ON_PHOTO} bottom-[-5%] left-[-4%] w-[20%]`} />
        )}
        <CountryStamp id={`${headingId}-kyoto`} stamp={KYOTO} ink='deep' rotate={6} className={`${ON_PHOTO} left-[52%] top-[34%] w-[17%]`} />
      </div>
    </section>
  );
}

// ---- 11. Your map with snapshots along its foot ----------------------------------------------------

// Five small prints in a row over the map's bottom edge, each its own tilt and height; on a phone
// three, bigger
const STRIP_PRINTS = [
  ['250', 'bottom-[2%] left-0 w-[34%] -rotate-[5deg] sm:left-[1%] sm:w-[19%]'],
  ['818', 'hidden sm:block sm:bottom-0 sm:left-[20.5%] sm:w-[19%] sm:rotate-3'],
  ['604', 'bottom-0 left-[33%] w-[34%] rotate-2 sm:bottom-[3%] sm:left-[40.5%] sm:w-[19%] sm:-rotate-2'],
  ['764', 'hidden sm:block sm:bottom-[1%] sm:left-[60.5%] sm:w-[19%] sm:rotate-[4deg]'],
  ['392', 'bottom-[3%] right-0 w-[34%] rotate-[4deg] sm:bottom-[2%] sm:right-[1%] sm:w-[19%] sm:-rotate-[4deg]'],
];

function StripHero({ headingId, navy = false }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] justify-items-center gap-10 py-6'>
      <Words headingId={headingId} centred />
      <div aria-hidden='true' className='relative aspect-[4/3] w-full max-w-5xl sm:aspect-[16/9]'>
        <ShotPrint shot='world' className='left-[6%] top-0 w-[88%] -rotate-1 sm:left-[14%] sm:w-[72%]' />
        {STRIP_PRINTS.map(([id, place]) => (
          <Print key={id} id={id} className={place} />
        ))}
        <Mark navy={navy} id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='right-[2%] top-[-3%] w-[26%] rotate-6 sm:right-[10%] sm:w-[14%]' />
        <Stamp navy={navy} id={`${headingId}-fr`} code='FR' ink='green' rotate={-10} className='left-0 top-[2%] w-[24%] sm:left-[9%] sm:w-[12%]' />
      </div>
    </section>
  );
}

// ---- 18. Navy and paper, side by side -----------------------------------------------------------

const LEATHER = { backgroundImage: `url(${leatherTile})` };

/** Edge to edge (the lab draws it with no room round it): the navy half, then the paper half. */
function HalvesHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] lg:grid-cols-2'>
      <div className={`grid content-center px-4 py-12 sm:px-8 lg:py-20 lg:pl-12 lg:pr-24 ${NAVY_BAND}`} style={LEATHER}>
        <Words headingId={headingId} size='side' />
      </div>
      {/* The prints on the paper, the map print's left edge reaching across onto the navy */}
      <div aria-hidden='true' className='grid content-center px-4 py-12 sm:px-8 lg:py-16 lg:pr-12'>
        <div className='relative aspect-[5/4] w-full'>
          <ShotPrint shot='world' className='left-0 top-[10%] w-[72%] -rotate-3 lg:-left-[14%]' />
          <Print id='764' className='right-0 top-0 w-[46%] rotate-6' />
          <Print id='604' className='bottom-[2%] right-[4%] w-[50%] -rotate-2' />
          <Print id='392' className='bottom-0 left-[6%] w-[40%] rotate-3 lg:left-[-4%]' />
          <Mark id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='right-[30%] top-[-4%] w-[22%] -rotate-6' />
          <Stamp id={`${headingId}-pe`} code='PE' ink='orange' rotate={8} className='bottom-[-6%] left-[42%] w-[22%]' />
        </div>
      </div>
    </section>
  );
}

// ---- 19. Your map, big, with the words on a card ------------------------------------------------

function BigMapHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='relative grid grid-cols-[minmax(0,1fr)] py-6 lg:py-10'>
      <div aria-hidden='true' className='relative w-full lg:ml-auto lg:w-[78%]'>
        <ShotPrint shot='world' position='relative' className='rotate-1' />
        <Print id='764' className='-top-[7%] right-[14%] hidden w-[22%] -rotate-3 sm:block' />
        <Print id='392' className='-bottom-[8%] right-[-1%] w-[30%] rotate-6' />
        <Mark id={`${headingId}-stories`} top='TRAVEL' bottom='STORIES' waves className='-top-[6%] right-[0%] hidden w-[13%] rotate-12 sm:block' />
      </div>
      {/* The site's card over the map's left side; under it on a phone, over its foot */}
      <div className='atlas-card relative z-10 mx-3 -mt-12 grid p-7 sm:mx-8 sm:p-10 lg:absolute lg:left-0 lg:top-1/2 lg:m-0 lg:w-[46%] lg:-translate-y-1/2'>
        <Words headingId={headingId} size='card' onCard />
      </div>
    </section>
  );
}

// ---- 20. A wall of photos -----------------------------------------------------------------------

// Every home page photo, each hung a little crooked; on a phone the first nine
const WALL = ['250', '804', '818', '512', '356', '764', '360', '410', '392', '840', '604', '036', '076', '152', '242', '484', '504', '554', '740', '882'];
const WALL_TILTS = ['-rotate-2', 'rotate-1', '-rotate-1', 'rotate-2', 'rotate-[0.5deg]', '-rotate-[1.5deg]', 'rotate-[1.5deg]'];

function WallHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='relative grid grid-cols-[minmax(0,1fr)] gap-8 py-6'>
      <div aria-hidden='true' className='grid grid-cols-3 gap-3 sm:grid-cols-4 sm:gap-5 lg:grid-cols-5'>
        {WALL.map((id, i) => (
          <Print key={id} id={id} position='relative' className={`${WALL_TILTS[i % WALL_TILTS.length]} ${i >= 9 ? 'max-sm:hidden' : ''}`} />
        ))}
      </div>
      <div className='atlas-card grid p-7 max-lg:order-first sm:p-10 lg:absolute lg:left-1/2 lg:top-1/2 lg:w-[min(42rem,54%)] lg:-translate-x-1/2 lg:-translate-y-1/2'>
        <Words headingId={headingId} centred size='card' onCard />
      </div>
    </section>
  );
}

// ---- 21. Words over a faint world map -------------------------------------------------------------

// The photos pinned beside their places, each hanging to the side of its pin away from the words in
// the middle: Hawaii's (840) to the right of its pin, as it's at the map's very edge
const ATLAS_PINS = [
  { id: '840', side: 'right', tilt: '-rotate-3' },
  { id: '604', side: 'left', tilt: 'rotate-2' },
  { id: '392', side: 'right', tilt: 'rotate-3' },
  { id: '764', side: 'right', tilt: '-rotate-2' },
  { id: '036', side: 'right', tilt: 'rotate-2' },
];

function AtlasHero({ headingId }) {
  const land = useMemo(() => worldByPastel().map(({ d }) => d).join(' '), []);
  return (
    <section aria-labelledby={headingId} className='relative grid grid-cols-[minmax(0,1fr)] gap-10 py-10 lg:py-16'>
      <div aria-hidden='true' className='absolute inset-x-0 top-1/2 aspect-[2000/840] -translate-y-1/2 max-sm:hidden'>
        <svg viewBox={WORLD_VIEW_BOX} className='absolute inset-0 size-full'>
          <path d={land} className='fill-ground-ink opacity-[0.08]' />
        </svg>
        {ATLAS_PINS.map(({ id, side, tilt }) => {
          const spot = spotOf(...PHOTO[id].point);
          return (
            <React.Fragment key={id}>
              <span className={`absolute w-[11%] -translate-y-1/2 ${side === 'left' ? '-translate-x-[108%]' : 'translate-x-[8%]'}`} style={{ left: spot.left, top: spot.top }}>
                <Print id={id} position='relative' className={tilt} />
              </span>
              <span className='absolute size-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-atlas-cream bg-(--atlas-red-top) shadow-paper' style={{ left: spot.left, top: spot.top }} />
            </React.Fragment>
          );
        })}
      </div>
      <div className='relative grid w-full max-w-xl justify-self-center'>
        <Words headingId={headingId} centred size='card' />
      </div>
      {/* On a phone the map's too small to pin anything on: the four prints under the words */}
      <div aria-hidden='true' className='relative aspect-[50/47] w-full sm:hidden'>
        {ROW_PRINTS.map(([id, place]) => (
          <Print key={id} id={id} className={place} />
        ))}
      </div>
    </section>
  );
}

// ---- 22. A flight path through your photos --------------------------------------------------------

// Four stops down the column, right then left in turn, a band clear between them for the path
const STOPS = [
  { id: '250', place: 'Mont Saint-Michel', year: '2019', className: 'right-[2%] top-0 rotate-3' },
  { id: '818', place: 'Giza', year: '2021', className: 'left-[2%] top-[25%] -rotate-3' },
  { id: '392', place: 'Mount Fuji', year: '2023', className: 'right-[2%] top-[50%] rotate-2' },
  { id: '764', place: 'Railay', year: '2025', className: 'left-[2%] top-[75%] -rotate-2' },
];

function RouteHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.85fr)]'>
      <Words headingId={headingId} size='side' />
      <div aria-hidden='true' className='relative aspect-[20/26] w-full max-w-xl justify-self-center'>
        {/* The bar's dashed flight path, winding from stop to stop down to the plane */}
        <svg viewBox='0 0 100 100' preserveAspectRatio='none' className='absolute inset-0 size-full text-ground-gold'>
          <path d='M 56 1 C 62 10, 42 22, 46 32 S 60 50, 54 60 S 40 76, 48 86 S 64 96, 72 97' fill='none' stroke='currentColor' strokeWidth='2' strokeDasharray='7 7' vectorEffect='non-scaling-stroke' />
        </svg>
        {STOPS.map((stop) => (
          <figure key={stop.id} className={`absolute m-0 grid w-[42%] gap-2 ${stop.className}`}>
            <Print id={stop.id} position='relative' />
            <figcaption className='text-center text-xs font-bold uppercase tracking-xl text-ground-gold'>
              {stop.place} · {stop.year}
            </figcaption>
          </figure>
        ))}
        <FaPlane className='absolute bottom-[1%] left-[72%] -translate-y-1/2 text-3xl text-ground-gold' />
      </div>
    </section>
  );
}

// ---- 23. Your travels in numbers --------------------------------------------------------------------

const NUMBERS = [
  ['34', 'Countries'],
  ['2,816', 'Photos'],
  ['19', 'Trips'],
  ['57', 'Stamps'],
];

function NumbersHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] items-center gap-12 py-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.9fr)]'>
      <Words headingId={headingId} size='side' />
      {/* Two photos tucked behind the ticket's top edge, the ticket in front of their feet */}
      <div aria-hidden='true' className='relative grid pt-[20%]'>
        <Print id='604' className='left-[8%] top-0 w-[42%] -rotate-6' />
        <Print id='392' className='right-[6%] top-[2%] w-[42%] rotate-3' />
        <StubTicket as='div' icon={FaGlobeEurope} number={1} className='z-10'>
          <p className='text-xs font-bold uppercase tracking-xl text-atlas-gold'>A map like yours, in numbers</p>
          <dl className='grid grid-cols-2 gap-x-8 gap-y-5 pt-3'>
            {NUMBERS.map(([number, label]) => (
              <div key={label} className='grid gap-1 border-b border-dashed border-atlas-gold-muted pb-3'>
                <dt className='order-2 text-sm uppercase tracking-xl opacity-85'>{label}</dt>
                <dd className='order-1 text-4xl font-bold leading-none text-atlas-title sm:text-5xl'>{number}</dd>
              </div>
            ))}
          </dl>
        </StubTicket>
        <Mark id={`${headingId}-wish`} top='WISH YOU' bottom='WERE HERE' waves className='right-[2%] top-[-4%] w-[20%] rotate-12' />
      </div>
    </section>
  );
}

// ---- 24. Framed, with the passport office's seal ------------------------------------------------

function SealHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='relative grid justify-items-center py-16 sm:py-20'>
      {/* Four prints tucked behind the frame's corners, from sm */}
      <div aria-hidden='true' className='absolute inset-0 max-sm:hidden'>
        <Print id='250' className='left-[1%] top-[6%] w-[24%] -rotate-6' />
        <Print id='392' className='right-[1%] top-[10%] w-[24%] rotate-6' />
        <Print id='604' className='bottom-[6%] left-[3%] w-[24%] rotate-3' />
        <Print id='764' className='bottom-[4%] right-[2%] w-[24%] -rotate-3' />
      </div>
      {/* The frame on the page's own ground (atlas-leather: the paper, or the leather in dark mode) */}
      <div className='atlas-leather relative w-full max-w-4xl rounded-2xl border-4 border-double border-ground-gold px-6 pb-12 pt-24 shadow-paper sm:px-12'>
        <span aria-hidden='true' className='atlas-leather absolute left-1/2 top-0 grid -translate-x-1/2 -translate-y-1/2 rounded-full p-2'>
          <PassportOfficeStamp ink='text-ground-gold' className='w-32 sm:w-40' />
        </span>
        <Words headingId={headingId} centred size='side' />
      </div>
    </section>
  );
}

// ---- 25. Photos between the words ----------------------------------------------------------------

/** A travel photo the size of a word, on its deckle-edged print, set in a line of words. */
function WordPrint({ id, tilt }) {
  return (
    <span aria-hidden='true' className={`deckle-shadow mx-[0.12em] inline-block w-[1.5em] align-middle ${tilt}`}>
      <span className='deckle-print deckle-print-hero block'>
        <span className='block aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <img src={photo(id)} alt='' loading='lazy' decoding='async' className='block size-full object-cover' />
        </span>
      </span>
    </span>
  );
}

function InlineHero({ headingId }) {
  const [first, second, ...rest] = W.tagline.split(' ');
  return (
    <section aria-labelledby={headingId} className='grid grid-cols-[minmax(0,1fr)] justify-items-center gap-8 py-6 text-center text-ground-ink'>
      <div className='ground-inset grid justify-items-center gap-6'>
        <LinedKicker>{W.kicker}</LinedKicker>
        <p className='text-[clamp(2.5rem,6vw,6rem)] font-bold italic leading-[1.2] text-ground-title'>
          {first} <WordPrint id='392' tilt='-rotate-6' /> {second} <WordPrint id='764' tilt='rotate-3' /> {rest.join(' ')}
        </p>
        <h2 id={headingId} className='grid gap-2 text-2xl font-bold leading-tight sm:text-4xl'>
          <span className='uppercase tracking-wide'>{W.title}</span> <span className='text-xl italic sm:text-2xl'>{W.under}</span>
        </h2>
        <GoldSwash className='h-4 w-48 text-ground-gold sm:w-64' />
        <p className='max-w-2xl text-lg italic leading-relaxed text-ground-muted sm:text-xl'>{W.lede}</p>
      </div>
      <div className='ground-inset grid'>
        <Buttons centred />
      </div>
    </section>
  );
}

// The heroes, by their design's id (utils/heroLab/heroOptions.js HERO_DESIGNS: a blue one names
// the hero it draws on the navy as its `hero`)
const LAB_HEROES = {
  roll: RollHero,
  prints: PrintsHero,
  product: ProductHero,
  ticket: TicketHero,
  frame: FrameHero,
  list: ListHero,
  stamped: StampedHero,
  fan: FanHero,
  collage: CollageHero,
  mirror: MirrorHero,
  strip: StripHero,
  halves: HalvesHero,
  bigmap: BigMapHero,
  wall: WallHero,
  atlas: AtlasHero,
  route: RouteHero,
  numbers: NumbersHero,
  seal: SealHero,
  inline: InlineHero,
  'collage-atlas': CollageAtlasHero,
  'collage-tickets': (props) => <CollageAtlasHero {...props} tickets='little' />,
  'collage-buttons': (props) => <CollageAtlasHero {...props} tickets='buttons' />,
  'collage-buttons-cream': (props) => <CollageAtlasHero {...props} tickets='buttons' look='cream' />,
  'collage-tickets-dark-edge': (props) => <CollageAtlasHero {...props} tickets='little' edge='dark' />,
  'collage-tickets-light-edge': (props) => <CollageAtlasHero {...props} tickets='little' edge='light' />,
  'collage-tickets-dark-land': (props) => <CollageAtlasHero {...props} tickets='little' edge='light' fill='dark' />,
};

/**
 * Dev only (the hero lab): one of the home page's top's designs, `design` its hero's id; its heading
 * `headingId`; `navy` when it stands on the navy (the lab's frame draws the navy itself).
 */
export default function LabHero({ design, headingId, navy = false }) {
  const Hero = LAB_HEROES[design] || RollHero;
  return <Hero headingId={headingId} navy={navy} />;
}
