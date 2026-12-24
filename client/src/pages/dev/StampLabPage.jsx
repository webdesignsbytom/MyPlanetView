import React from 'react';
// Icons
// Assets
import bucketPostmarkPicture from '@/assets/bucketList/travel-postmark-640.png';
// Constants
import { DEV_STAMP_LAB_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { adFreeStamps } from '@/utils/data/pricingData';
// Utils
import { countryName } from '@/utils/map/countries';
import { STAMP_SHAPES, stampLook } from '@/utils/passport/passportBook';
import { WORN_SEEDS } from '@/utils/passport/wornInk';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import CountryStamp from '@/components/common/CountryStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import Postmark from '@/components/common/Postmark';
import RubberStamp from '@/components/common/RubberStamp';
import { WornFilter } from '@/components/common/WornInk';
import SavedStamp from '@/components/common/SavedStamp';
import PrivateStamp from '@/components/about/PrivateStamp';
import GuideStamp from '@/components/countries/CountryStamp';
import DailyStats from '@/components/daily/DailyStats';
import AirportStamp from '@/components/flights/AirportStamp';
import MapPostmark from '@/components/map/Postmark';
import TicketVisitStamp from '@/components/map/TicketVisitStamp';
import WorldCoverageStamp from '@/components/map/stats/WorldCoverageStamp';
import { worldShare } from '@/utils/map/travelStatWords';
import { cityStampsFor } from '@/utils/countries/cityStamps';
import { guideStampFoot } from '@/utils/countries/guideStamp';
import AdStamp from '@/components/offers/AdStamp';
import OneShotSeenStamp from '@/components/oneShots/OneShotSeenStamp';
import OneShotStamp from '@/components/oneShots/OneShotStamp';
import EntryStamp from '@/components/passport/EntryStamp';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import PassportStamp from '@/components/passport/PassportStamp';
import StampOutline from '@/components/passport/StampOutline';
import PlanStamp from '@/components/plans/PlanStamp';
import { AdFreeStamp, ExtraMapsStamp, GiftStamp } from '@/components/pricing/PricingStamps';
import SiteStamp from '@/components/site/SiteStamp';
import VsModeStamp from '@/components/vs/VsModeStamp';
import ScrapbookPostmark from '@/components/scrapbook/art/Postmark';
// Styles: the stamps' inks and looks, which their pages load
import '@/styles/prints.css';
import '@/styles/countryGuide.css';
import '@/styles/scrapbook.css';

// A postmark's ink, by the name each entry below gives it (styles/prints.css, the gold token, a
// country guide's red)
const INKS = {
  red: 'postmark-red',
  brown: 'postmark-brown',
  green: 'postmark-green',
  blue: 'postmark-blue',
  gold: 'text-atlas-gold',
  guide: 'guide-stamp-ink',
};

// The daily landmark's six squares, in the middle of its "Six tries" postmark (as DailyHero draws them)
const SIX_SQUARES = (
  <g fill='currentColor'>
    {[0, 1, 2, 3, 4, 5].map((index) => (
      <rect key={index} x={71 + (index % 3) * 21} y={82 + Math.floor(index / 3) * 21} width='16' height='16' rx='2' />
    ))}
  </g>
);

// Every postmark the site draws (components/common/Postmark.jsx), each design once, in the look of
// the first place it's used, with every place that uses it (and how it differs there)
const POSTMARKS = [
  { id: 'name', top: 'MY PLANET', bottom: 'VIEW', middle: 'mountains', ink: 'brown', where: 'About (top)' },
  { id: 'stories', top: 'TRAVEL', bottom: 'STORIES', waves: true, ink: 'red', where: 'About (top)' },
  { id: 'aboard', top: 'ALL', bottom: 'ABOARD', middle: 'train', waves: 'left', ink: 'brown', where: 'About (photo row); Countries index (no lines)' },
  { id: 'wish', top: 'WISH YOU', bottom: 'WERE HERE', waves: true, ink: 'red', where: 'About (photo row), Pricing (photo row); Home (keepsakes, no lines)' },
  {
    id: 'voyage',
    top: 'BON',
    bottom: 'VOYAGE',
    middle: 'ship',
    waves: 'left',
    ink: 'brown',
    where: 'About (photo row); Home (no lines); Passport (green, no lines); a trip’s photo (green, lines right)',
  },
  { id: 'air', top: 'AIR', bottom: 'MAIL', ink: 'blue', where: 'FAQ; Passport, month pages (lines right); Vs mode (lines left); Countries index (brown)' },
  { id: 'someday', top: 'ONE DAY', bottom: 'SOMEDAY', ink: 'red', where: 'Bucket list' },
  { id: 'race', top: 'RACE YOUR', bottom: 'FRIENDS', waves: true, ink: 'red', where: 'Challenges (top)' },
  { id: 'world', top: 'AROUND THE', bottom: 'WORLD', middle: 'ship', ink: 'blue', where: 'Challenges (top)' },
  { id: 'first', top: 'FIRST', bottom: 'PLACE', middle: 'medal', waves: 'left', ink: 'green', where: 'Challenges (photo row)' },
  { id: 'finish', top: 'FINISH', bottom: 'LINE', middle: 'compass', waves: true, ink: 'blue', where: 'Challenges (photo row)' },
  { id: 'next', top: 'WHERE', bottom: 'NEXT?', waves: true, ink: 'red', where: 'Countries index' },
  { id: 'safe', top: 'SAFE', bottom: 'TRAVELS', waves: 'left', ink: 'blue', where: 'Country guides' },
  { id: 'guess', top: 'GUESS THE', bottom: 'COUNTRY', middle: 'globe', ink: 'red', where: 'Daily landmark' },
  { id: 'where-in', top: 'WHERE IN', bottom: 'THE WORLD?', middle: 'compass', ink: 'brown', where: 'Daily landmark' },
  { id: 'new-day', top: 'NEW EVERY', bottom: 'DAY', waves: 'left', ink: 'blue', where: 'Daily landmark' },
  { id: 'six', top: 'SIX TRIES', bottom: 'TO GUESS', middle: SIX_SQUARES, ink: 'green', where: 'Daily landmark' },
  { id: 'answered', top: 'QUESTIONS', bottom: 'ANSWERED', middle: 'compass', waves: 'left', ink: 'red', where: 'FAQ' },
  { id: 'guide', top: 'TRAVEL', bottom: 'GUIDE', middle: 'globe', waves: true, ink: 'red', where: 'FAQ' },
  { id: 'control', top: 'PASSPORT', bottom: 'CONTROL', middle: 'ship', waves: true, ink: 'green', where: 'FAQ; Passport (red, a globe, no lines)' },
  // The month is a date: kept whole when printed worn
  { id: 'best-time', top: 'DECEMBER', bottom: 'BEST TIME', middle: 'compass', ink: 'green', keep: { top: 'date' }, where: 'Month pages (each its own month)' },
  { id: 'worldwide', top: 'DECEMBER', bottom: 'WORLDWIDE', middle: 'globe', ink: 'guide', keep: { top: 'date' }, where: 'Month pages, by “Worldwide”' },
  { id: 'pass', top: 'BOARDING', bottom: 'PASS', ink: 'brown', where: 'Pricing (top)' },
  { id: 'plans', top: 'TRAVEL', bottom: 'PLANS', waves: true, ink: 'red', where: 'Pricing (top)' },
  { id: 'see', top: 'SEE THE', bottom: 'WORLD', middle: 'mountains', waves: true, ink: 'brown', where: 'Pricing (photo row)' },
  { id: 'head', top: 'HEAD TO', bottom: 'HEAD', middle: 'medal', ink: 'red', where: 'Vs mode' },
  { id: 'album', top: 'PHOTO', bottom: 'ALBUM', middle: 'globe', ink: 'red', where: 'Home' },
  { id: 'love', top: 'SENT WITH', bottom: 'LOVE', ink: 'blue', where: 'Home' },
  { id: 'lifetime', top: 'ONCE IN A', bottom: 'LIFETIME', middle: 'mountains', ink: 'green', where: 'Home' },
  { id: 'welcome', thinRing: true, top: 'WELCOME', bottom: 'ABOARD', ink: 'gold', ground: 'card', where: 'The welcome dialog' },
  { id: 'end-plane', thinRing: true, waves: 'left', ink: 'gold', ground: 'navy', where: 'Slideshow end card' },
  { id: 'end-place', thinRing: true, middle: 'mountains', waves: 'right', ink: 'gold', ground: 'navy', where: 'Slideshow end card (the landmark’s kind, else mountains)' },
];

// A landmark stamp's id for each shape the passport draws (its shape comes from its id)
const landmarkIdWithShape = (shape) => {
  for (let i = 0; i < 500; i += 1) if (stampLook(`lm-${i}`).shape === shape) return `lm-${i}`;
  return 'lm-0';
};

const AIRPORTS = [
  { airport: { code: 'NRT', city: 'Tokyo', place: 'JP', nation: null }, day: '2019-06-12' },
  { airport: { code: 'EDI', city: 'Edinburgh', place: 'GB', nation: 'XC' }, day: '2021-08-03' },
  { airport: { code: 'VCE', city: 'Venezia (VE)', place: 'IT', nation: null }, day: '2026-02-13' },
  { airport: { code: 'JFK', city: 'New York', place: 'US', nation: null }, day: '2017-10-21' },
];

const nothing = () => {};

// The groups, in the page's order, each with the buttons' words at the top
const SECTIONS = [
  { id: 'postmarks', name: 'Postmarks' },
  { id: 'gold-postmarks', name: 'Gold postmarks' },
  { id: 'rubber-stamps', name: 'Round rubber stamps' },
  { id: 'country-stamps', name: 'Country stamps' },
  { id: 'passport-stamps', name: 'Passport stamps' },
  { id: 'airport-stamps', name: 'Airport stamps' },
  { id: 'site-stamps', name: 'Site and notice stamps' },
];

const goToSection = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });

// The worn print for the stamps not worn on the site (the airport and the site stamps), tried in
// the worn row: the site's worn look (components/common/WornInk.jsx) over the tile's drawing, in
// its pixels, each tile its own seed
const wornId = (i) => `stamp-worn-${WORN_SEEDS[i % WORN_SEEDS.length]}`;

function WornInkFilters() {
  return (
    <svg aria-hidden='true' focusable='false' width='0' height='0' className='absolute' data-worn-filters=''>
      <defs>
        {WORN_SEEDS.map((seed) => (
          <WornFilter key={seed} id={`stamp-worn-${seed}`} seed={seed} />
        ))}
      </defs>
    </svg>
  );
}

/**
 * One stamp: drawn on a tile of the ground it sits on (TILE_GROUNDS), its name under it and where
 * the site uses it. `worn` names a WornInkFilters filter to print it worn. `poster` puts the
 * tile in the poster look, as the passport and the map's loading screen draw theirs.
 */
// The ground under each stamp, as the site has it (the page is in the atlas look, so each is seen
// in the ink it has there, light and dark): the page's own (cream paper, or in dark mode the navy
// leather), a card (navy, or cream in dark mode), the navy that stays navy in both (the bar, the
// slideshow), or the passport's and the map's poster paper
const TILE_GROUNDS = {
  page: 'rounded-lg border border-current/20',
  card: 'atlas-card',
  navy: 'rounded-lg bg-atlas-deep text-atlas-cream',
  poster: 'bg-paper-cream text-atlas-night',
};

// The drawing's box in a tile, a stamp's picture or drawing in its middle
const DRAWING = 'grid w-full place-items-center [&>img]:max-h-36 [&>img]:object-contain [&>svg]:max-h-36';

function StampTile({ name, where, ground = 'page', poster = false, wide = false, worn = null, draw = null, children }) {
  const tile = poster ? `poster-look rounded-lg border border-current/20 ${TILE_GROUNDS.poster}` : TILE_GROUNDS[ground];
  const width = wide ? 'max-w-80' : 'max-w-56';
  return (
    <figure className={`m-0 grid content-start gap-2 ${wide ? 'sm:col-span-2' : ''}`} data-stamp-tile={name}>
      <div className={`relative grid min-h-40 place-items-center overflow-hidden p-4 ${tile}`} data-keep-navy={ground === 'navy' ? '' : undefined}>
        {worn ? (
          // Printed worn, but never a bit missing from a place's name or a date (24 Dec 2026, the
          // user's word: "with the damaged/worn effect, never effect the name of the places or the
          // dates on the stamps"): the worn copy leaves out the words marked data-stamp-keep, and a
          // second copy of the same stamp lays just those words over it, unworn. `draw(copy)` draws
          // the stamp, its ids ending in `copy`, so the two copies' ids differ
          <div className={`grid w-full ${width}`}>
            <div
              className={`${DRAWING} col-start-1 row-start-1 [&_[data-stamp-keep]]:invisible`}
              style={{ filter: `url(#${worn})` }}
              data-stamp-worn={worn}
            >
              {draw('')}
            </div>
            <div
              aria-hidden='true'
              className={`${DRAWING} col-start-1 row-start-1 [&_*]:invisible [&_[data-stamp-keep]]:visible [&_[data-stamp-keep]_*]:visible`}
              data-stamp-kept=''
            >
              {draw('-words')}
            </div>
          </div>
        ) : (
          <div className={`${DRAWING} ${width}`}>{draw ? draw('') : children}</div>
        )}
      </div>
      <figcaption className='grid gap-0.5'>
        <strong className='leading-snug'>{name}</strong>
        {where ? <span className='text-sm leading-snug opacity-80'>{where}</span> : null}
      </figcaption>
    </figure>
  );
}

function Section({ id, title, note, children }) {
  return (
    <section id={id} aria-labelledby={`${id}-heading`} className='grid scroll-mt-4 gap-4' data-stamp-section={id}>
      <div className='grid gap-1'>
        <h2 id={`${id}-heading`} className='font-atlas text-2xl'>
          {title}
        </h2>
        {note ? <p className='max-w-3xl opacity-80'>{note}</p> : null}
      </div>
      <div className='grid grid-cols-2 gap-6 sm:grid-cols-[repeat(auto-fill,minmax(12rem,1fr))]'>{children}</div>
    </section>
  );
}

/**
 * One stamp from each group, for the row at the top (22 Dec 2026, the user's wish: "at the top of
 * the new dev page add one style in each style or section for review"), keyed by the group's id
 * so every group in SECTIONS has one: `shows` names the stamp drawn.
 */
const ONE_OF_EACH = {
  postmarks: {
    shows: 'Bon voyage (About, Home, the passport, a trip’s photo)',
    wornOnSite: true,
    draw: (suffix = '', worn = false) => (
      <Postmark id={`lab-one-postmark${suffix}`} top='BON' bottom='VOYAGE' middle='ship' waves worn={worn} aria-hidden='true' className='postmark-green block h-auto w-full' />
    ),
  },
  'gold-postmarks': { shows: 'First Class (Pricing’s tickets)', ground: 'card', alwaysPerfect: true, draw: () => <PlanStamp planId='PREMIUM' /> },
  'rubber-stamps': { shows: 'Passport office (Contact, the passport)', ground: 'card', alwaysPerfect: true, draw: () => <PassportOfficeStamp /> },
  'country-stamps': {
    shows: 'France (the map’s loading screen, the pages’ photos)',
    wornOnSite: true,
    draw: (suffix = '', worn = false) => <CountryStamp id={`lab-one-country${suffix}`} code='FR' worn={worn} className='block h-auto w-full' />,
  },
  'passport-stamps': {
    shows: 'Entry stamp, visited (the passport)',
    poster: true,
    wornOnSite: true,
    draw: (_suffix, worn = false) => <EntryStamp countryCode='FR' status='VISITED' enteredOn='2019-04-12' worn={worn} />,
  },
  'airport-stamps': { shows: 'Tokyo (the flight log)', poster: true, draw: () => <AirportStamp airport={AIRPORTS[0].airport} firstFlownOn={AIRPORTS[0].day} /> },
  'site-stamps': { shows: 'Saved (forms, once saved)', ground: 'card', draw: () => <SavedStamp /> },
};

// The rectangular stamps tried with a laurel sprig either side of the name (24 Dec 2026, the
// user's wish: "try the laurel sprigs on the stamps page"): a visit, a home with its own name, the
// longest name, and a guide's stamp
const LAUREL_TRIAL = [
  { name: 'France, with laurels', where: 'Entry stamp · visited', poster: true, props: { countryCode: 'FR', status: 'VISITED', enteredOn: '2019-04-12' } },
  { name: 'Japan, with laurels', where: 'Entry stamp · lived', poster: true, props: { countryCode: 'JP', status: 'LIVED', enteredOn: '2015-09-01' } },
  { name: 'A long name, with laurels', where: 'Entry stamp · visited', poster: true, props: { countryCode: 'CF', status: 'VISITED', enteredOn: '2021-03-08' } },
  {
    name: 'Guide stamp, with laurels',
    where: 'A country guide, under “Overview”',
    wide: true,
    props: { countryCode: 'PT', foot: guideStampFoot('PT', ['Olá', 'Bem-vindo']), inkClass: 'guide-stamp-ink' },
  },
];

// A country stamp in the loading screen's cream ink is printed on the map's navy loading screen,
// and all but vanishes on the cream paper: its tile is navy
const inkGround = (stamp) => (stamp.loadingInk === 'cream' ? 'navy' : 'page');

// The groups the one-of-each rows take a stamp from; the worn row leaves out the
// kinds that are always printed perfect, the gold postmarks and the round rubber stamps (24 Dec
// 2026, the user's word: "they can always be perfect this type of stamp")
const SAMPLED_SECTIONS = SECTIONS.filter((section) => ONE_OF_EACH[section.id]);
const WORN_SECTIONS = SAMPLED_SECTIONS.filter((section) => !ONE_OF_EACH[section.id].alwaysPerfect);

// The kinds printed worn on the site (24 Dec 2026, the user's wishes: "apply the worn look to
// exactly these stamps on the dev page", then "apply the stamp changes from the dev page site
// wide"): the pages' postmarks (all but the thin-ringed ones), every country stamp and every
// passport stamp, each wearing itself (components/common/WornInk.jsx), so their groups below show
// them as the site does; the clean row asks for them clean (`worn` false)

/**
 * Dev server only (22 Dec 2026, the user's wish: "a dev page with all the stamps we have anywhere
 * on the site grouped by type"): every stamp the site draws, grouped by kind, each with its name
 * and where it's used, and buttons at the top to go to each group. The postmarks are listed here
 * by hand (POSTMARKS), each design once: a new postmark on a page goes in the list too.
 */
function StampLabPage() {
  const pageHelmet = helmetData[DEV_STAMP_LAB_PAGE_URL];
  return (
    <>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_STAMP_LAB_PAGE_URL} />
      <div className='atlas-page atlas-paperwork grid min-h-svh'>
        <main id='main-content' tabIndex={-1} aria-labelledby='stamp-lab-heading' className='grid gap-12 p-6' data-stamp-lab=''>
          <WornInkFilters />
          <div className='grid gap-2'>
            <h1 id='stamp-lab-heading' className='font-atlas text-3xl'>
              Stamps
            </h1>
            <p className='max-w-3xl opacity-80'>Every stamp the site draws, grouped by kind, with where each is used.</p>
          </div>
          <nav aria-label='Kinds of stamp' className='atlas-paperwork grid grid-cols-[repeat(auto-fill,minmax(13rem,1fr))] gap-2'>
            {SECTIONS.map((section) => (
              <button key={section.id} type='button' className='btn-paper [--btn-size:1rem]' onClick={() => goToSection(section.id)}>
                {section.name}
              </button>
            ))}
          </nav>

          <Section id='one-of-each' title='One of each' note='A stamp from every group below, to review them side by side. The buttons above go to each whole group.'>
            {SAMPLED_SECTIONS.map((section) => {
              const sample = ONE_OF_EACH[section.id];
              return (
                <StampTile key={section.id} name={section.name} where={sample.shows} ground={sample.ground} poster={sample.poster}>
                  {sample.draw()}
                </StampTile>
              );
            })}
          </Section>

          <Section id='one-of-each-worn' title='One of each, worn' note='The same stamps printed worn, as a real rubber stamp is: as sharp as the clean ones, with a few little bits missing where the ink didn’t take.'>
            {WORN_SECTIONS.map((section, i) => {
              const sample = ONE_OF_EACH[section.id];
              return (
                <StampTile
                  key={section.id}
                  name={section.name}
                  where={sample.shows}
                  ground={sample.ground}
                  poster={sample.poster}
                  worn={sample.wornOnSite ? null : wornId(i)}
                  draw={(copy) => sample.draw(`-worn${copy}`, true)}
                />
              );
            })}
          </Section>

          <Section
            id='trial-laurels'
            title='Trial: laurel sprigs'
            note='The rectangular stamps with a laurel sprig either side of the country’s name, beside France as it is now. Between the sprigs the name has less room, so a long name is set smaller.'
          >
            <StampTile name='France, as now' where='Entry stamp · visited' poster>
              <EntryStamp countryCode='FR' status='VISITED' enteredOn='2019-04-12' />
            </StampTile>
            {LAUREL_TRIAL.map((stamp) => (
              <StampTile key={stamp.name} name={stamp.name} where={stamp.where} poster={stamp.poster} wide={stamp.wide}>
                <EntryStamp {...stamp.props} laurels />
              </StampTile>
            ))}
          </Section>

          <Section
            id='postmarks'
            title='Postmarks'
            note='The round postmarks over the pages’ photos and cards (components/common/Postmark.jsx), each design once, and the other round postmarks.'
          >
            {POSTMARKS.map((mark) => (
              <StampTile
                key={mark.id}
                name={[mark.top, mark.bottom].filter(Boolean).join(' · ') || 'No words'}
                where={mark.where}
                ground={mark.ground}
                draw={() => (
                  <Postmark
                    id={`lab-postmark-${mark.id}`}
                    top={mark.top}
                    bottom={mark.bottom}
                    middle={mark.middle}
                    waves={mark.waves}
                    thinRing={mark.thinRing}
                    keep={mark.keep}
                    aria-hidden='true'
                    className={`block h-auto w-full ${INKS[mark.ink]}`}
                  />
                )}
              />
            ))}
            <StampTile name='Travel bucket list' where='Bucket list (the user’s own picture, yellow ink)'>
              <img src={bucketPostmarkPicture} alt='' width={640} height={426} className='block h-auto w-full' />
            </StampTile>
            <StampTile name='One Shots: seen' where='A One Shot’s page, once ticked'>
              <OneShotSeenStamp id='lab-one-shot-seen' top='KENYA' bottom='12 JUN 2019' word='SEEN' />
            </StampTile>
            <StampTile name='Visit status' where='The map’s hover postcard' poster>
              <MapPostmark>Visited</MapPostmark>
            </StampTile>
            <StampTile name='Scrapbook postmark' where='The scrapbook, a landmark’s page and the cover' poster>
              <ScrapbookPostmark place='France' day='12 Apr 2019' />
            </StampTile>
          </Section>

          <Section id='gold-postmarks' title='Gold postmarks' note='The passport postmark with wavy lines either side (components/common/WavyPostmark.jsx).'>
            {[
              ['FREE', 'Economy'],
              ['REGULAR', 'Business'],
              ['PREMIUM', 'First Class'],
            ].map(([planId, planName]) => (
              <StampTile key={planId} name={`Travel class · ${planName}`} where='Pricing’s tickets, the account, map settings' ground='card'>
                <PlanStamp planId={planId} />
              </StampTile>
            ))}
            <StampTile name='World coverage' where='The map’s travel statistics' poster wide>
              <WorldCoverageStamp share={worldShare(45, 197)} countries={45} countriesInWorld={197} />
            </StampTile>
            <StampTile name='Your record' where='Daily landmark, after a game' ground='card'>
              <DailyStats stats={{ played: 42, won: 37, streak: 5, best: 12, bestStreak: 12 }} />
            </StampTile>
          </Section>

          <Section id='rubber-stamps' title='Round rubber stamps' note='A ring of words round a band, pressed at a tilt (components/common/RoundStamp.jsx).'>
            <StampTile name='Passport office' where='Contact page, the passport' ground='card'>
              <PassportOfficeStamp />
            </StampTile>
            <StampTile name='Private until you share' where='About' ground='card'>
              <PrivateStamp ink='text-atlas-night' />
            </StampTile>
            <StampTile name='Vs mode' where='Challenges (Vs mode’s card), Vs mode' ground='card'>
              <VsModeStamp />
            </StampTile>
            <StampTile name='Extra maps' where='Pricing' ground='card'>
              <ExtraMapsStamp />
            </StampTile>
            {adFreeStamps.map((stamp) => (
              <StampTile key={stamp.planId} name={`Ad free · ${stamp.top}`} where='Pricing' ground='card'>
                <AdFreeStamp planId={stamp.planId} top={stamp.top} foot={stamp.foot} tilt={stamp.tilt} />
              </StampTile>
            ))}
            <StampTile name='Gift' where='Pricing' ground='card'>
              <GiftStamp />
            </StampTile>
            {['WILDLIFE', 'WONDERS', 'JOURNEYS'].map((list) => (
              <StampTile key={list} name={`One Shots · ${list.toLowerCase()}`} where='One Shots' ground='card'>
                <OneShotStamp list={list} />
              </StampTile>
            ))}
          </Section>

          <Section
            id='country-stamps'
            title='Country stamps'
            note={`The map loading screen’s ${LOADING_STAMPS.length} country stamps (components/common/CountryStamp.jsx), each in its loading ink. Also on the pages’ photos: About, the bucket list, challenges, the country guides and their index, the FAQ, Pricing, the passport, the daily landmark, Vs mode, the month pages, the home page and a trip’s top.`}
          >
            {LOADING_STAMPS.map((stamp) => (
              <StampTile
                key={stamp.code}
                name={countryName(stamp.code) || stamp.code}
                where={`${stamp.code} · ${stamp.loadingInk} ink`}
                ground={inkGround(stamp)}
                draw={() => <CountryStamp id={`lab-country-${stamp.code}`} code={stamp.code} className='block h-auto w-full' />}
              />
            ))}
            {/* A country guide's two city stamps, the same kind, for every guide's country (here
                Angola, which the loading screen has no stamp for) */}
            {cityStampsFor('AO').map((stamp, i) => (
              <StampTile
                key={stamp.place}
                name={`City stamp · ${stamp.place}`}
                where='A country guide’s top (two cities of its country)'
                draw={() => <CountryStamp id={`lab-city-${i}`} stamp={stamp} ink={i ? 'orange' : 'deep'} className='block h-auto w-full' />}
              />
            ))}
          </Section>

          <Section id='passport-stamps' title='Passport stamps' note='The passport book’s stamps, in its poster look, and the country guides’ entry stamp.'>
            <StampTile
              name='Entry stamp · visited'
              where='The passport, a country’s page'
              poster
              draw={() => <EntryStamp countryCode='FR' status='VISITED' enteredOn='2019-04-12' />}
            />
            <StampTile
              name='Entry stamp · lived'
              where='The passport, a country’s page'
              poster
              draw={() => <EntryStamp countryCode='JP' status='LIVED' enteredOn='2015-09-01' />}
            />
            <StampTile name='Guide stamp' where='A country guide, under “Overview”' wide draw={() => <GuideStamp code='PT' lines={['Olá', 'Bem-vindo']} />} />
            {STAMP_SHAPES.map((shape) => (
              <StampTile
                key={shape}
                name={`Landmark stamp · ${shape}`}
                where='The passport, a landmark seen'
                poster
                draw={() => (
                  <LandmarkStamp stamp={{ landmarkId: landmarkIdWithShape(shape), name: 'Eiffel Tower', stampedOn: '2019-04-12', isUnesco: false, photo: null }} countryCode='FR' />
                )}
              />
            ))}
            <StampTile
              name='Landmark stamp on its page'
              where='The passport, with its words'
              poster
              draw={() => (
                <ul className='m-0 grid list-none p-0'>
                  <PassportStamp stamp={{ landmarkId: 'lm-1', name: 'Colosseum', stampedOn: '2019-06-02', isUnesco: true, photoCount: 0, photoChosen: false, photo: null }} countryCode='IT' onOpenPhoto={nothing} />
                </ul>
              )}
            />
            <StampTile
              name='Stamp still to get'
              where='The passport, a landmark not seen yet'
              poster
              draw={() => (
                // Drawn small, beside the landmark's name in the passport's list of those still to get
                <div className='grid grid-cols-[1.25rem_minmax(0,1fr)] items-center gap-2 rounded-md border-2 border-dotted border-colour9/60 px-2 py-1 text-xs'>
                  <StampOutline landmarkId='lm-7' />
                  <span>Sagrada Família</span>
                </div>
              )}
            />
          </Section>

          <Section id='airport-stamps' title='Airport stamps' note='One for every airport in the flight log (components/flights/AirportStamp.jsx).'>
            {AIRPORTS.map(({ airport, day }) => (
              <StampTile key={airport.code} name={`${airport.code} · ${airport.city}`} where='The flight log' poster>
                <AirportStamp airport={airport} firstFlownOn={day} />
              </StampTile>
            ))}
          </Section>

          <Section id='site-stamps' title='Site and notice stamps'>
            <StampTile name='The site’s name' where='The bar at the top of every page' ground='navy'>
              <span className='grid h-14 w-full place-items-center'>
                <SiteStamp />
              </span>
            </StampTile>
            <StampTile name='Advert' where='Offers (the travel adverts)'>
              <AdStamp />
            </StampTile>
            <StampTile name='Saved' where='Forms, once saved' ground='card'>
              <SavedStamp />
            </StampTile>
            <StampTile name='Rubber stamp with words' where='Cards and tickets'>
              <RubberStamp lines={['Admit', 'one']} />
            </StampTile>
            {['VISITED', 'LIVED', 'WANT_TO_GO'].map((status) => (
              <StampTile key={status} name={`Ticket · ${status.toLowerCase().replace(/_/g, ' ')}`} where='A country’s ticket on the map' poster>
                <TicketVisitStamp status={status} />
              </StampTile>
            ))}
          </Section>

        </main>
      </div>
    </>
  );
}

export default StampLabPage;
