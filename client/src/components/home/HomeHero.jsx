import React from 'react';
import { Link } from 'react-router-dom';
// Styles: the deckle-edged prints and the postmarks' inks
import '@/styles/prints.css';
// Context
import { useAuth } from '@/auth/AuthContext';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import GoldSwash from '@/components/common/GoldSwash';
import PlaneArrow from '@/components/common/PlaneArrow';
import Postmark from '@/components/common/Postmark';
// Utils
import { CompanyName } from '@/utils/constants/constants';
import { ABOUT_PAGE_URL, MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { cityStampsFor } from '@/utils/countries/cityStamps';
import { homeHero, homeHeroTickets } from '@/utils/data/homeData';
import { HOME_HERO_PHOTOS, HOME_PLACES } from '@/utils/home/destinations';
import { homeShot } from '@/utils/home/homeShots';

// The three travel photos on the collage (the credits page credits each): Mount Fuji over the
// map's top corner, Machu Picchu and Railay Beach along its foot
const PHOTO = Object.fromEntries(HOME_PLACES.filter((place) => HOME_HERO_PHOTOS.includes(place.id)).map((place) => [place.id, place]));

// ---- The words ------------------------------------------------------------------------------------

// A slim ticket in the site's navy (styles/stubTicket.css stub-ticket-slim, built from its tokens
// so it stays navy in both modes, as the band it's on does): its word on the stub behind a punched
// perforation, then its line and, under it, its small line; tilted a little, as tickets dropped on
// a desk. The notches show the band. Narrower stub on a phone, so the lines have room
const TICKET_NOTCH = 'absolute left-[calc(4.5rem-0.5rem-1px)] size-4 rounded-full border border-atlas-gold-muted bg-(--atlas-night) sm:left-[calc(6rem-0.5rem-1px)]';
const TICKET_TILTS = ['-rotate-1', 'rotate-1 sm:translate-x-4', '-rotate-[0.5deg]'];

function HeroTicket({ ticket, tilt }) {
  return (
    <li
      className={`relative grid min-h-16 lg:min-h-0 grid-cols-[4.5rem_minmax(0,1fr)] overflow-hidden rounded-xl border border-atlas-gold-muted bg-linear-to-b from-(--atlas-raised) to-(--atlas-deep) text-atlas-cream shadow-paper outline-1 outline-offset-[-5px] outline-dashed outline-atlas-gold-muted/70 sm:grid-cols-[6rem_minmax(0,1fr)] ${tilt}`}
      data-home-ticket={ticket.id}
    >
      <span aria-hidden='true' className='grid place-items-center border-r-2 border-dashed border-atlas-gold-muted/80 bg-linear-to-b from-(--atlas-raised) to-transparent px-1 text-base font-bold uppercase tracking-wide text-atlas-gold sm:px-2 sm:text-lg sm:tracking-wider'>
        {ticket.stub}
      </span>
      <span className='grid content-center gap-1.5 px-3 py-3 sm:px-4 lg:py-[min(0.75rem,1.2svh)]'>
        <span className='font-bold leading-snug text-atlas-title'>{ticket.line}</span>
        <span className='text-2xs font-semibold uppercase tracking-xl text-atlas-gold'>
          {/* "Every photo on its country and trip, search by place…" to a screen reader */}
          <span className='sr-only'>, </span>
          {ticket.small}
        </span>
      </span>
      <span aria-hidden='true' className={`${TICKET_NOTCH} -top-2`} />
      <span aria-hidden='true' className={`${TICKET_NOTCH} -bottom-2`} />
    </li>
  );
}

/**
 * The left-hand side: the site's name between a gold line, the h1 in big capitals with its last
 * part in italics under it, the gold swash, the tag line, what the site does on three tickets, and
 * the two buttons: the burgundy one signs up (or opens your map once you're signed in), the navy
 * one shows how it works (About). Nothing under them: the member's quote and the countries members
 * have coloured in that were under the old top's button aren't in the lab's design (24 Dec 2026, the
 * user's word: "this text wasnt in the mock up"); the quotes are in their section below (HomeQuotes).
 */
function HeroWords() {
  const { user } = useAuth();
  return (
    <div className='relative grid justify-items-start gap-6 lg:gap-[min(1.5rem,2.6svh)]'>
      <div className='ground-inset grid justify-items-start gap-5 lg:gap-[min(1.25rem,2.2svh)]'>
        <p className='grid grid-cols-[auto_minmax(2rem,4rem)] items-center gap-3 text-sm uppercase tracking-xl text-ground-muted'>
          <span>{CompanyName}</span>
          <span aria-hidden='true' className='h-0.5 bg-ground-gold' />
        </p>
        <h1 id='home-heading' className='grid max-w-full gap-[0.2em] text-[clamp(2.75rem,min(4.4vw,7.4svh),5rem)] font-bold leading-none text-ground-title'>
          <span className='text-balance uppercase tracking-wide'>
            {homeHero.titleTop} {homeHero.titleMain}
          </span>{' '}
          <span className='text-[0.42em] italic leading-tight'>{homeHero.titleBottom}</span>
        </h1>
        <GoldSwash className='h-4 w-48 text-ground-gold sm:w-64' />
        <p className='max-w-3xl text-3xl font-bold italic leading-snug sm:text-4xl lg:text-[min(2.25rem,4.4svh)]' data-home-tagline=''>
          {homeHero.tagline}
        </p>
      </div>
      <ul className='grid w-full max-w-md gap-3 lg:gap-[min(0.75rem,1.2svh)]'>
        {homeHeroTickets.map((ticket, i) => (
          <HeroTicket key={ticket.id} ticket={ticket} tilt={TICKET_TILTS[i]} />
        ))}
      </ul>
      {/* One size of lettering for the two (--btn-size) */}
      <div className='ground-inset grid gap-3 sm:grid-flow-col sm:justify-start'>
        <Link to={user ? MAP_PAGE_URL : SIGN_UP_PAGE_URL} className='btn-atlas grid grid-flow-col items-center justify-center gap-2 whitespace-nowrap [--btn-size:1.15rem]'>
          {user ? homeHero.ctaSignedIn : homeHero.cta}
          <PlaneArrow />
        </Link>
        <Link to={ABOUT_PAGE_URL} className='btn-paper grid grid-flow-col items-center justify-center gap-2 whitespace-nowrap [--btn-size:1.15rem]'>
          {homeHero.second}
          <PlaneArrow />
        </Link>
      </div>
    </div>
  );
}

// ---- The collage --------------------------------------------------------------------------------

/** A travel photo on a deckle-edged print (styles/prints.css, About's), placed by `className`. */
function Print({ id, className }) {
  return (
    <div className={`deckle-shadow absolute ${className}`} data-home-photo={id}>
      <div className='deckle-print deckle-print-hero'>
        <div className='aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <img src={PHOTO[id].image} alt='' decoding='async' className='block size-full object-cover' />
        </div>
      </div>
    </div>
  );
}

/** Your world map (utils/home/homeShots.js 'world') on the biggest print: the page's largest paint, fetched first. */
function MapPrint() {
  const picture = homeShot('world');
  if (!picture) return null;
  const sizes = '(min-width: 1024px) 34rem, 90vw';
  return (
    <div className='deckle-shadow absolute left-[8%] top-[14%] w-[84%] -rotate-1' data-home-photo='world'>
      <div className='deckle-print deckle-print-hero'>
        <picture className='block aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <source type='image/avif' srcSet={picture.avif} sizes={sizes} />
          <img src={picture.src} srcSet={picture.webp} sizes={sizes} alt='' fetchPriority='high' decoding='async' className='block size-full object-cover' />
        </picture>
      </div>
    </div>
  );
}

// The stamps round the photos, as the daily landmark's top mixes them (components/daily/
// DailyHero.jsx): four postmarks and five city stamps, each city one of a place in or by the photos
// (Tokyo, Kyoto and Hakone for Fuji, Cusco for Machu Picchu, Chiang Mai for Railay), each its own shape and
// size. Those on the navy in its gold and cream; those pressed on a photo or the map in their colours
const KYOTO = { ...cityStampsFor('JP')[1], shape: 'triangle' };
const CUSCO = { ...cityStampsFor('PE')[1], shape: 'rectangle' };
const CHIANG_MAI = { ...cityStampsFor('TH')[1], shape: 'octagon' };
// Hakone, the lake town at Fuji's foot, in Japan's stamp's look (24 Dec 2026, the user's wish: a
// green city stamp on the navy over Fuji's photo), in the site's one green (the user: "we have been
// using the same colour throughout")
const HAKONE = { ...cityStampsFor('JP')[1], place: 'HAKONE', shape: 'pill' };
const STAMP = 'absolute block h-auto';
const ON_NAVY = `${STAMP} text-atlas-gold opacity-90`;
const ON_PHOTO = `${STAMP} z-10`;

function HeroStamps() {
  return (
    <>
      <Postmark id='home-postmark-wish' top='WISH YOU' bottom='WERE HERE' waves className={`${ON_NAVY} left-[1%] top-[2%] w-[24%] -rotate-12`} data-home-stamp='wish' />
      {/* Green, the other green stamps' green (24 Dec 2026, the user's wish), laid on flat: the
          postmarks' multiply blend, made for the cream paper, turns it near black on the navy */}
      <Postmark id='home-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`${STAMP} text-poster-green opacity-90 bottom-[-6%] left-[36%] w-[20%] rotate-6`} data-home-stamp='name' />
      <CountryStamp id='home-stamp-tokyo' code='JP' ink='cream' rotate={-6} className={`${STAMP} left-[38%] top-[-8%] w-[21%]`} data-home-stamp='tokyo' />
      {/* Yellow (24 Dec 2026, the user's wish) */}
      <CountryStamp id='home-stamp-chiang-mai' stamp={CHIANG_MAI} ink='yellow' rotate={8} className={`${STAMP} right-[-6%] top-[40%] w-[17%]`} data-home-stamp='chiang-mai' />
      <Postmark id='home-postmark-picture' top='PICTURE' bottom='YOUR TRAVEL' middle='globe' className={`${ON_PHOTO} postmark-red right-[-1%] top-[22%] w-[14%] rotate-12`} data-home-stamp='picture' />
      <Postmark id='home-postmark-stories' top='TRAVEL' bottom='STORIES' middle='compass' waves='left' className={`${ON_PHOTO} postmark-blue left-[12%] top-[36%] w-[22%] -rotate-6`} data-home-stamp='stories' />
      <CountryStamp id='home-stamp-cusco' stamp={CUSCO} ink='orange' rotate={8} className={`${ON_PHOTO} left-[27%] top-[57%] w-[17%]`} data-home-stamp='cusco' />
      <CountryStamp id='home-stamp-hakone' stamp={HAKONE} ink='green' rotate={-6} className={`${STAMP} right-[-2%] top-[-14%] w-[20%]`} data-home-stamp='hakone' />
      {/* Across the beach photo's top corner and the map (24 Dec 2026, the user's wish) */}
      <CountryStamp id='home-stamp-kyoto' stamp={KYOTO} ink='deep' rotate={6} className={`${ON_PHOTO} left-[50%] top-[58%] w-[17%]`} data-home-stamp='kyoto' />
    </>
  );
}

/**
 * The home page's top (24 Dec 2026, the user's pick from the hero lab, /dev/hero-lab design 32:
 * "thats perfect lets use it on the home page"; the travel collage behind the title and the
 * turning globe before): on the navy leather in both modes (atlas-band), a faint world map across
 * it from its very top, its countries a shade darker than the navy and edged in a faded cream line
 * (styles/home.css, from scripts/generate-home-world.mjs). The words on the left (on a phone,
 * first), and on the right your world map on a print with three travel photos over its corners,
 * stamped all round. Decorative but for the words and buttons.
 */
export default function HomeHero() {
  return (
    <div className='atlas-band relative grid overflow-hidden' data-home-hero=''>
      <span aria-hidden='true' className='home-world home-world-land' data-home-world='' />
      <span aria-hidden='true' className='home-world home-world-edges' />
      {/* The screen's whole width, as the lab drew it (24 Dec 2026, the user's words: "you dont
          have to use max width on it"); on a wide screen one screen tall below the bar, its words
          and collage sized by the screen's height so they fit ("should only be the screen height
          max on desktops"), taller only if a very short screen can't hold them */}
      <div className='relative grid w-full grid-cols-[minmax(0,1fr)] items-center gap-12 px-4 pb-24 pt-20 sm:px-8 lg:h-[calc(100svh-var(--site-bar-height))] lg:min-h-fit lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)] lg:px-12 lg:py-[2.5svh] xl:px-16'>
        <HeroWords />
        <div aria-hidden='true' className='relative aspect-[5/4] w-full lg:w-[min(100%,calc((100svh-var(--site-bar-height)-10svh)*1.2))] lg:justify-self-center' data-home-collage=''>
          <MapPrint />
          <Print id='392' className='right-0 top-0 w-[40%] rotate-6' />
          <Print id='604' className='bottom-[3%] left-0 w-[40%] rotate-3' />
          <Print id='764' className='bottom-0 right-[3%] w-[40%] -rotate-3' />
          <HeroStamps />
        </div>
      </div>
    </div>
  );
}
