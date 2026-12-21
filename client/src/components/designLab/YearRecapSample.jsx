import React, { useId, useRef } from 'react';
// Icons
import { FaPlay, FaShareAlt } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import CloseStamp from '@/components/common/CloseStamp';
import LuggageTag from '@/components/map/LuggageTag';
import PosterImage from '@/components/map/PosterImage';
import EntryStamp from '@/components/passport/EntryStamp';
import RecapSlide from '@/components/recap/RecapSlide';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import { LabDialogFrame, TICKET_LABEL } from './shareDialog/labParts';
// Utils
import { countryName } from '@/utils/map/countries';
import { postersFor } from '@/utils/map/posterData';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
import { YEAR_RECAP_SAMPLE as Y } from '@/utils/designLab/yearRecapOptions';

const NOTHING = () => {};
const YEARS = [2026, 2025, 2024].map((y) => ({ value: String(y), label: String(y) }));
const count = (n) => n.toLocaleString('en-GB');
const STAMP_INK = 'text-atlas-gold';
// The year large, in the travel face, gold
const BIG_YEAR = 'font-travel leading-none text-atlas-gold-bright';
// The year's numbers, in the order the slides come
const NUMBERS = [
  { n: Y.countries, label: 'countries' },
  { n: Y.photos, label: 'photos' },
  { n: Y.stamps, label: 'stamps' },
  { n: Y.trips, label: 'trips' },
];

// A small photo, cropped square; `framed` in the white frame
function Shot({ shot, className = '', framed = true, style }) {
  return (
    <span className={`relative grid aspect-square overflow-hidden ${framed ? `border-2 ${PHOTO_FRAME} shadow-paper` : ''} ${className}`} style={style}>
      <img src={shot.thumbUrl} alt='' loading='lazy' className='absolute inset-0 size-full object-cover' />
    </span>
  );
}

function PlayButton() {
  return (
    <Button onClick={NOTHING}>
      <FaPlay aria-hidden='true' className='self-center text-xs' />
      <span>Play the slideshow</span>
    </Button>
  );
}

// The Year dropdown and whatever stands for "1 of 6" beside it, as the dialog's top row
function TopRow({ counter }) {
  const uid = useId();
  return (
    <div className='grid grid-cols-[minmax(0,1fr)_auto] items-end gap-3'>
      <FormField id={`${uid}-year`} label='Year' align='start'>
        <PlainOptionSelect value={String(Y.year)} onChange={NOTHING} options={YEARS} />
      </FormField>
      {counter}
    </div>
  );
}

const OneOfSix = () => <p className='pb-2 text-sm'>1 of {Y.slides}</p>;

function BackNext() {
  return (
    <div className='grid grid-cols-2 gap-2'>
      <Button quiet disabled onClick={NOTHING}>
        Back
      </Button>
      <Button onClick={NOTHING}>Next</Button>
    </div>
  );
}

// The luggage tag on the map that opens it, navy as on the map; `picture` at its left, `extra` under the words
function Tag({ picture = null, extra = null }) {
  return (
    <div className='grid justify-items-start' data-keep-navy=''>
      <LuggageTag as='section' aria-label={`Your ${Y.year} in travel`} className='max-w-[min(25rem,100%)] text-sm'>
        <span className={`grid items-center gap-3 ${picture ? 'grid-cols-[auto_minmax(0,1fr)_auto]' : 'grid-cols-[minmax(0,1fr)_auto]'}`}>
          {picture}
          <span className='grid gap-1'>
            <span className='font-semibold'>Your {Y.year} in travel is ready.</span>
            {extra}
            <button type='button' onClick={NOTHING} className='justify-self-start text-xs font-semibold text-poster-red-deep underline underline-offset-2'>
              See your year
            </button>
          </span>
          <span className='self-start'>
            <CloseStamp small onClick={NOTHING} label={`Close: your ${Y.year} in travel`} />
          </span>
        </span>
      </LuggageTag>
    </div>
  );
}

// 1. As it is now (components/recap/YearRecapDialog.jsx, RecapSlide's cover)
function NowDesign() {
  const headingRef = useRef(null);
  return (
    <>
      <TopRow counter={<OneOfSix />} />
      <section className='paper-aged grid min-h-72 content-start border-2 border-poster-brown p-4 sm:p-6'>
        <RecapSlide kind='cover' recap={{ year: Y.year }} map={{ name: Y.mapName }} card={null} onPlay={NOTHING} headingRef={headingRef} />
      </section>
      <BackNext />
    </>
  );
}

const NowTag = () => <Tag />;

// 2. Snapshots on the table: a fan of white-framed prints over the year
const FAN = [
  { tilt: -9, drop: 10 },
  { tilt: -4, drop: 2 },
  { tilt: 1, drop: 0 },
  { tilt: 5, drop: 3 },
  { tilt: 10, drop: 11 },
];

function Numbers({ narrow }) {
  return (
    <ul className={`grid w-full gap-2 ${narrow ? 'grid-cols-2' : 'grid-cols-4'}`}>
      {NUMBERS.map((item) => (
        <li key={item.label} className='grid justify-items-center rounded-lg border border-atlas-gold-muted bg-atlas-deep/60 px-2 py-2'>
          <span className='font-travel text-2xl leading-none text-atlas-gold'>{count(item.n)}</span>
          <span className='text-xs text-atlas-muted'>{item.label}</span>
        </li>
      ))}
    </ul>
  );
}

function SnapshotsDesign({ narrow }) {
  const fan = narrow ? FAN.slice(1, 4) : FAN;
  return (
    <>
      <TopRow counter={<OneOfSix />} />
      <section className='grid justify-items-center gap-4 rounded-sm border border-atlas-gold-muted bg-linear-to-b from-atlas-raised to-atlas-deep px-4 pb-6 pt-7 text-center'>
        <ul aria-hidden='true' className={`grid w-full max-w-lg px-3 ${narrow ? 'grid-cols-3' : 'grid-cols-5'}`}>
          {fan.map((place, i) => {
            const shot = Y.shots[i];
            return (
              <li key={shot.id} className='-mx-1.5 grid' style={{ transform: `translateY(${place.drop}px) rotate(${place.tilt}deg)`, zIndex: i === Math.floor(fan.length / 2) ? 2 : 1 }}>
                <span className={`grid gap-1 border-4 border-b-0 ${PHOTO_FRAME} shadow-paper`}>
                  <Shot shot={shot} framed={false} />
                  <span className='truncate px-1 pb-1 text-2xs font-semibold text-photo-ink'>{shot.place}</span>
                </span>
              </li>
            );
          })}
        </ul>
        <p className={`${TICKET_LABEL} pt-2`}>Your year in travel</p>
        <h3 className={`${BIG_YEAR} ${narrow ? 'text-7xl' : 'text-8xl'}`}>{Y.year}</h3>
        <p className='max-w-md text-sm'>
          {Y.mapName}: {Y.continents} continents, {Y.videos} videos and {Y.moments} moments too.
        </p>
        <Numbers narrow={narrow} />
        <PlayButton />
      </section>
      <BackNext />
    </>
  );
}

function SnapshotsTag() {
  return (
    <Tag
      picture={
        <span aria-hidden='true' className='grid grid-cols-3 pl-1'>
          {Y.shots.slice(0, 3).map((shot, i) => (
            <Shot key={shot.id} shot={shot} className='-ml-2 size-9' style={{ transform: `rotate(${(i - 1) * 8}deg)`, zIndex: i === 1 ? 2 : 1 }} />
          ))}
        </span>
      }
    />
  );
}

// 3. What's inside: the slides to come, each with its own small picture
const THUMB = 'grid size-14 place-items-center overflow-hidden';

function ComingUp() {
  const poster = postersFor('IT')[0];
  const rows = [
    {
      name: 'The places',
      words: `${Y.countries} countries on ${Y.continents} continents`,
      picture: poster ? <PosterImage poster={poster} ratio='1/1' alt='' className={`${THUMB} border-2 ${PHOTO_FRAME}`} imgClassName='object-cover' /> : null,
    },
    { name: 'The photos', words: `${count(Y.photos)} photos and ${Y.videos} videos`, picture: <Shot shot={Y.shots[2]} className='size-14' /> },
    {
      name: 'The stamps',
      words: `${Y.stamps} landmarks stamped`,
      picture: (
        <span className={`${THUMB} rounded-md border border-atlas-gold-muted bg-atlas-deep p-1`}>
          <EntryStamp countryCode={Y.entries[0].code} status='VISITED' enteredOn={Y.entries[0].on} inkClass={STAMP_INK} />
        </span>
      ),
    },
    { name: 'The trips', words: `${Y.trips} trips and ${Y.moments} moments`, picture: <Shot shot={Y.shots[6]} className='size-14' /> },
    {
      name: 'Share your year',
      words: 'A picture of it to post',
      picture: (
        <span className={`${THUMB} rounded-md border border-atlas-gold-muted bg-atlas-deep text-xl text-atlas-gold`}>
          <FaShareAlt aria-hidden='true' />
        </span>
      ),
    },
  ];
  return (
    <section className='grid content-start gap-2' aria-label='Coming up'>
      <p className={TICKET_LABEL}>Coming up</p>
      <ol className='grid gap-2'>
        {rows.map((row, i) => (
          <li key={row.name}>
            <button
              type='button'
              onClick={NOTHING}
              className='grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 rounded-lg border border-atlas-gold-muted/60 bg-atlas-deep/50 p-2 text-left transition-colors hover:border-atlas-gold'
            >
              {row.picture}
              <span className='grid min-w-0'>
                <span className='font-semibold'>{row.name}</span>
                <span className='text-xs text-atlas-muted'>{row.words}</span>
              </span>
              <span className='pr-1 font-travel text-lg text-atlas-gold'>{i + 2}</span>
            </button>
          </li>
        ))}
      </ol>
    </section>
  );
}

// The six slides as numbered steps, the first on
function Steps() {
  return (
    <ol aria-label={`Slide 1 of ${Y.slides}`} className='grid grid-cols-6 gap-1 pb-1.5'>
      {Array.from({ length: Y.slides }, (_, i) => (
        <li
          key={i}
          className={`grid size-7 place-items-center rounded-full border font-travel text-xs ${i ? 'border-atlas-gold-muted text-atlas-muted' : 'month-best'}`}
        >
          {i + 1}
        </li>
      ))}
    </ol>
  );
}

function ContentsDesign({ narrow }) {
  return (
    <>
      {/* On a phone the steps go under the year, as beside it they squeezed the dropdown */}
      <TopRow counter={narrow ? null : <Steps />} />
      {narrow ? <Steps /> : null}
      <section className={`grid gap-6 rounded-sm border border-atlas-gold-muted bg-atlas-raised p-5 ${narrow ? '' : 'grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)] items-center'}`}>
        <div className='grid justify-items-center gap-3 text-center'>
          <p className={TICKET_LABEL}>Your year in travel</p>
          <h3 className={`${BIG_YEAR} ${narrow ? 'text-7xl' : 'text-8xl'}`}>{Y.year}</h3>
          <p className='max-w-xs text-sm'>Here’s {Y.year} on “{Y.mapName}”, in five slides.</p>
          <PlayButton />
        </div>
        <ComingUp />
      </section>
      <BackNext />
    </>
  );
}

function ContentsTag() {
  return (
    <Tag
      extra={
        <>
          <span className='text-xs'>
            {Y.countries} countries · {count(Y.photos)} photos · {Y.stamps} stamps
          </span>
          <span aria-hidden='true' className='grid grid-cols-[repeat(4,2rem)] gap-1.5 py-0.5'>
            {Y.shots.slice(0, 4).map((shot) => (
              <Shot key={shot.id} shot={shot} className='size-8' />
            ))}
          </span>
        </>
      }
    />
  );
}

// 4. Passport page: the year among its entry stamps, prints along the foot
const PRINT_TILTS = [-3, 2, -1, 3, -2, 1, -3, 2];

function StampsDesign({ narrow }) {
  const [a, b, c, d] = Y.entries;
  const stamp = (entry) => (
    <span key={entry.code} className={`grid ${narrow ? 'w-[7.5rem]' : 'w-32'} justify-self-center`}>
      <EntryStamp countryCode={entry.code} status='VISITED' enteredOn={entry.on} inkClass={STAMP_INK} />
    </span>
  );
  const prints = Y.shots.slice(0, narrow ? 4 : 8);
  const year = (
    <div className='grid justify-items-center gap-2 text-center'>
      <p className={TICKET_LABEL}>Your year in travel</p>
      <h3 className={`${BIG_YEAR} ${narrow ? 'text-7xl' : 'text-8xl'}`}>{Y.year}</h3>
      <p className='max-w-56 text-sm'>
        {Y.countries} countries, {Y.entries.length} of them new: their stamps are in your passport.
      </p>
    </div>
  );
  return (
    <>
      <TopRow counter={<OneOfSix />} />
      <section className='grid gap-5 rounded-sm border-2 border-atlas-gold-muted bg-atlas-deep p-2'>
        <div className='grid gap-5 rounded-xs border border-dashed border-atlas-gold-muted/60 px-4 pb-5 pt-6'>
          {narrow ? (
            <>
              <div aria-hidden='true' className='grid grid-cols-2 gap-3'>
                {[a, b].map(stamp)}
              </div>
              {year}
              <div aria-hidden='true' className='grid grid-cols-2 gap-3'>
                {[c, d].map(stamp)}
              </div>
            </>
          ) : (
            <div className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-4'>
              <div aria-hidden='true' className='grid gap-6'>
                {[a, b].map(stamp)}
              </div>
              {year}
              <div aria-hidden='true' className='grid gap-6'>
                {[c, d].map(stamp)}
              </div>
            </div>
          )}
          <ul
            aria-hidden='true'
            className={`grid justify-center gap-3 border-t border-dashed border-atlas-gold-muted/60 pt-5 ${narrow ? 'grid-cols-[repeat(4,3.5rem)]' : 'grid-cols-[repeat(8,4.5rem)]'}`}
          >
            {prints.map((shot, i) => (
              <li key={shot.id} className='relative grid' style={{ transform: `rotate(${PRINT_TILTS[i]}deg)` }}>
                <Shot shot={shot} />
                {i === prints.length - 1 ? (
                  <span className='absolute inset-0 grid place-items-center bg-atlas-deep/70 font-travel text-base text-atlas-cream'>+{count(Y.photos - prints.length + 1)}</span>
                ) : null}
              </li>
            ))}
          </ul>
          <div className='grid justify-items-center'>
            <PlayButton />
          </div>
        </div>
      </section>
      <BackNext />
    </>
  );
}

function StampsTag() {
  const [entry] = Y.entries;
  return (
    <Tag
      picture={
        <span aria-hidden='true' className='grid w-16'>
          <EntryStamp countryCode={entry.code} status='VISITED' enteredOn={entry.on} inkClass={STAMP_INK} />
        </span>
      }
      extra={<span className='text-xs'>{Y.entries.length} new stamps, {count(Y.photos)} photos</span>}
    />
  );
}

// 5. Film strip: the year's photos as frames, a bar of six parts for the slides
function Holes({ n }) {
  return (
    <span aria-hidden='true' className='grid grid-flow-col justify-between px-1.5'>
      {Array.from({ length: n }, (_, i) => (
        <span key={i} className='h-1.5 w-2.5 rounded-[2px] bg-atlas-cream/70' />
      ))}
    </span>
  );
}

function FilmStrip({ frames, holes, small = false }) {
  return (
    <span aria-hidden='true' className={`grid ${small ? 'gap-1 py-1' : 'gap-2 py-2'} rounded-sm bg-photo-ink`}>
      <Holes n={holes} />
      <span className={`grid ${small ? 'gap-1 px-1' : 'gap-1.5 px-2'}`} style={{ gridTemplateColumns: `repeat(${frames.length}, minmax(0, 1fr))` }}>
        {frames.map((shot) => (
          <span key={shot.id} className='relative grid aspect-[4/3] overflow-hidden rounded-[2px]'>
            <img src={shot.thumbUrl} alt='' loading='lazy' className='absolute inset-0 size-full object-cover' />
          </span>
        ))}
      </span>
      <Holes n={holes} />
    </span>
  );
}

function Bar() {
  return (
    <div aria-label={`Slide 1 of ${Y.slides}`} role='img' className='grid w-28 grid-cols-6 gap-1 pb-3.5'>
      {Array.from({ length: Y.slides }, (_, i) => (
        <span key={i} className={`h-1.5 rounded-full ${i ? 'bg-atlas-gold-muted/40' : 'bg-atlas-gold'}`} />
      ))}
    </div>
  );
}

function FilmDesign({ narrow }) {
  return (
    <>
      <TopRow counter={<Bar />} />
      <section className='grid justify-items-center gap-4 rounded-sm border border-atlas-gold-muted bg-atlas-raised px-4 pb-6 pt-5 text-center'>
        <div className='grid w-full -rotate-1'>
          <FilmStrip frames={Y.shots.slice(0, narrow ? 3 : 6)} holes={narrow ? 12 : 26} />
        </div>
        <p className={`${TICKET_LABEL} pt-1`}>Your year in travel</p>
        <h3 className={`${BIG_YEAR} ${narrow ? 'text-7xl' : 'text-8xl'}`}>{Y.year}</h3>
        <p className='max-w-md text-sm'>
          {count(Y.photos)} photos and {Y.videos} videos from {Y.countries} countries, ready to play, with a poster at each new country.
        </p>
        <PlayButton />
        <p className='text-xs text-atlas-muted'>Or Next for the year in numbers</p>
      </section>
      <BackNext />
    </>
  );
}

function FilmTag() {
  return (
    <Tag
      extra={
        <span className='grid w-44 py-0.5'>
          <FilmStrip frames={Y.shots.slice(0, 3)} holes={9} small />
        </span>
      }
    />
  );
}

// 6. Magazine cover: a wall of photos with the year across it as a masthead
function MosaicDesign({ narrow }) {
  const wall = Y.shots.slice(0, narrow ? 6 : 10);
  return (
    <>
      <TopRow counter={<OneOfSix />} />
      <section className='grid gap-4'>
        <div className='relative grid overflow-hidden rounded-sm border-2 border-atlas-gold-muted'>
          <ul aria-hidden='true' className={`grid gap-0.5 bg-atlas-deep ${narrow ? 'grid-cols-3' : 'grid-cols-5'}`}>
            {wall.map((shot) => (
              <li key={shot.id} className='grid'>
                <Shot shot={shot} framed={false} />
              </li>
            ))}
          </ul>
          <div className='absolute inset-x-0 top-1/2 grid -translate-y-1/2 justify-items-center gap-1 border-y-2 border-atlas-gold bg-atlas-deep/90 px-4 py-3 text-center'>
            <p className={TICKET_LABEL}>Your year in travel</p>
            <h3 className={`${BIG_YEAR} ${narrow ? 'text-6xl' : 'text-7xl'}`}>{Y.year}</h3>
            <p className='text-sm italic text-atlas-cream'>{Y.mapName}</p>
          </div>
        </div>
        <div className={`grid items-center gap-3 ${narrow ? '' : 'grid-cols-[minmax(0,1fr)_auto]'}`}>
          <div className='grid gap-1'>
            <p className={TICKET_LABEL}>In this issue</p>
            <p className='text-sm'>
              {Y.countries} countries, {count(Y.photos)} photos, {Y.stamps} stamps, {Y.trips} trips and the card to share. New this year: {['PT', 'IE', 'NL', 'US'].map(countryName).join(', ')}.
            </p>
          </div>
          <PlayButton />
        </div>
      </section>
      <BackNext />
    </>
  );
}

function MosaicTag() {
  return (
    <Tag
      picture={
        <span aria-hidden='true' className='grid size-12 grid-cols-2 gap-px overflow-hidden rounded-xs border-2 border-photo-white bg-photo-white'>
          {Y.shots.slice(0, 4).map((shot) => (
            <Shot key={shot.id} shot={shot} framed={false} />
          ))}
        </span>
      }
    />
  );
}

// 7. The user's mix (yearRecapOptions.js 'pick'): 3's cover with no steps and no Year label over the
// dropdown, its left a portrait photo with the year over its foot; 4's tag
function PickDesign({ narrow }) {
  const cover = Y.shots[1];
  return (
    <>
      <PlainOptionSelect ariaLabel='Year' value={String(Y.year)} onChange={NOTHING} options={YEARS} />
      <section className={`grid gap-5 rounded-sm border border-atlas-gold-muted bg-atlas-raised p-5 ${narrow ? '' : 'grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)]'}`}>
        <div className={`relative grid overflow-hidden rounded-sm ${narrow ? 'aspect-[3/4]' : ''}`}>
          <img src={cover.displayUrl} alt='' className='absolute inset-0 size-full object-cover' />
          {/* Navy rising from the foot, so the year reads over the photo (higher on a phone, where the words take more of it) */}
          <div
            className={`relative grid content-end justify-items-center gap-3 bg-linear-to-t from-atlas-deep via-atlas-deep/75 to-transparent px-4 pb-6 pt-28 text-center ${
              narrow ? 'from-35% via-65% to-95%' : 'from-25% via-55% to-80%'
            }`}
          >
            <p className={TICKET_LABEL}>Your year in travel</p>
            <h3 className={`${BIG_YEAR} ${narrow ? 'text-7xl' : 'text-8xl'}`}>{Y.year}</h3>
            <p className='max-w-xs text-sm text-atlas-cream'>
              Here’s {Y.year} on “{Y.mapName}”, in five slides.
            </p>
            <PlayButton />
          </div>
        </div>
        <ComingUp />
      </section>
      <BackNext />
    </>
  );
}

const DESIGNS = {
  now: [NowDesign, NowTag],
  snapshots: [SnapshotsDesign, SnapshotsTag],
  contents: [ContentsDesign, ContentsTag],
  stamps: [StampsDesign, StampsTag],
  film: [FilmDesign, FilmTag],
  mosaic: [MosaicDesign, MosaicTag],
  pick: [PickDesign, StampsTag],
};

/**
 * "Your year in travel" drawn on the design lab's page (22 Dec 2026, the user's wish: "the year in
 * travel container needs redesigning ... try some with a few images in small on the page to show
 * whats to come"; utils/designLab/yearRecapOptions.js): `design` one of YEAR_RECAP_DESIGNS' ids, its
 * tag on the map then the dialog on its cover; `narrow` a phone's width. Nothing works here: the
 * year, the buttons and the close stamps do nothing.
 */
function YearRecapSample({ design, narrow = false }) {
  const [Design, DesignTag] = DESIGNS[design] ?? DESIGNS.now;
  return (
    <div className='grid w-full justify-items-center gap-6'>
      <div className={`grid w-full ${narrow ? 'max-w-[21rem]' : 'max-w-4xl'}`}>
        <DesignTag />
      </div>
      <LabDialogFrame title='Your year in travel' width={narrow ? 'max-w-[21rem]' : 'max-w-4xl'} data-lab-year-recap={design}>
        <Design narrow={narrow} />
      </LabDialogFrame>
    </div>
  );
}

export default YearRecapSample;
