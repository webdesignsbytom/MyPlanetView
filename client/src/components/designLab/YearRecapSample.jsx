import React, { useState } from 'react';
// Icons
import { FaPlay, FaShareAlt } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import CloseStamp from '@/components/common/CloseStamp';
import LuggageTag from '@/components/map/LuggageTag';
import PosterImage from '@/components/map/PosterImage';
import EntryStamp from '@/components/passport/EntryStamp';
import RecapYearTickets from '@/components/recap/RecapYearTickets';
import { LabDialogFrame, TICKET_LABEL } from './shareDialog/labParts';
// Utils
import { postersFor } from '@/utils/map/posterData';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
import { YEAR_RECAP_SAMPLE as Y } from '@/utils/designLab/yearRecapOptions';

const NOTHING = () => {};
// Enough years for the tickets to scroll: sideways on a wide screen, down on a phone
const PICK_YEARS = [2026, 2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018, 2017];
const count = (n) => n.toLocaleString('en-GB');
const STAMP_INK = 'text-atlas-gold';
// The year large, in the travel face, gold
const BIG_YEAR = 'font-travel leading-none text-atlas-gold-bright';

// A small photo, cropped square, in the white frame
function Shot({ shot, className = '' }) {
  return (
    <span className={`relative grid aspect-square overflow-hidden border-2 ${PHOTO_FRAME} shadow-paper ${className}`}>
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

// The luggage tag on the map that opens it, navy as on the map, the year's first entry stamp at its
// left (the passport page's tag)
function StampsTag() {
  const [entry] = Y.entries;
  return (
    <div className='grid justify-items-start' data-keep-navy=''>
      <LuggageTag as='section' aria-label={`Your ${Y.year} in travel`} className='max-w-[min(25rem,100%)] text-sm'>
        <span className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3'>
          <span aria-hidden='true' className='grid w-16'>
            <EntryStamp countryCode={entry.code} status='VISITED' enteredOn={entry.on} inkClass={STAMP_INK} />
          </span>
          <span className='grid gap-1'>
            <span className='font-semibold'>Your {Y.year} in travel is ready.</span>
            <span className='text-xs'>
              {Y.entries.length} new stamps, {count(Y.photos)} photos
            </span>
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

// What's inside's list: the slides to come, each with its own small picture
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

// The user's mix (yearRecapOptions.js 'pick'): What's inside's cover with no steps and no Year label
// over the dropdown, its left a portrait photo with the year over its foot; the passport page's tag
function PickDesign({ narrow }) {
  const cover = Y.shots[1];
  // The years as the site's tickets (RecapYearTickets; the same day, the user's wish), pressable here
  const [year, setYear] = useState(Y.year);
  return (
    <>
      <RecapYearTickets years={PICK_YEARS} value={year} onChange={setYear} />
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
              Here’s {Y.year} on {Y.mapName}, in five slides.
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
  const [Design, DesignTag] = DESIGNS[design] ?? DESIGNS.pick;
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
