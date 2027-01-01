import React, { useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaBookOpen, FaCamera, FaLandmark, FaMapMarkedAlt, FaPen, FaPlay, FaPlus, FaTrashAlt } from 'react-icons/fa';
// Constants
import { countryPagePath } from '@/utils/countries/countryPages';
// Utils
import { STAMP_INK, STAMP_PILL } from '@/utils/layout/stampLook';
// Components
import CloseStamp from '@/components/common/CloseStamp';
import CountryTicketPoster from '@/components/map/CountryTicketPoster';
import MapActionButton from '@/components/map/MapActionButton';
import MapIconButton from '@/components/map/MapIconButton';
import TicketFoldHeading from '@/components/map/TicketFoldHeading';
import { PlaceBadgeIcon } from '@/components/map/StarBadge';
import MomentStamp from '@/components/moments/MomentStamp';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import TextInput from '@/components/ui/TextInput';

// Dev server only: a copy of a country's ticket on the map (components/map/CountryTicket.jsx,
// CountryTicketStub.jsx and CountryPanel.jsx's row of buttons, Moments and Album; a moment as
// components/moments/MomentCard.jsx draws it; 21 Dec 2026), for the button colour lab. India, as a
// sample: nothing saves, nothing opens, and its sections fold.

const PUNCH = 'pointer-events-none absolute h-5 w-5 rounded-full left-[5.875rem] nophone:left-[14.375rem] border border-atlas-gold atlas-navy';
const HEADER_AREAS =
  "[grid-template-areas:'kicker_actions'_'title_title'_'subtitle_subtitle'] lg:[grid-template-areas:'kicker_actions'_'title_actions'_'subtitle_actions'] sideways:[grid-template-areas:'title_actions'_'subtitle_actions']";
const OPEN_COUNTRY_CLASS = `${STAMP_PILL} ${STAMP_INK} h-7 border-[3px] px-2.5 text-xs lg:h-10 lg:border-4 lg:px-3.5 lg:text-sm phone:aspect-square phone:px-0 phone:text-sm`;

const STATUS_OPTIONS = [
  { value: 'NONE', label: 'Not yet' },
  { value: 'WANT_TO_GO', label: 'Want to go' },
  { value: 'VISITED', label: 'Visited' },
  { value: 'LIVED', label: 'Lived there' },
];
// The album's sample photos: the repo's test photos (assets/seed-photos/), served at /seed-photos
const PHOTOS = ['eiffel-tower', 'colosseum', 'alhambra', 'tower-bridge', 'sagrada-familia', 'venice-grand-canal'];
const NOTHING = () => {};

function LabCountryTicket() {
  const [status, setStatus] = useState('VISITED');
  const [firstWent, setFirstWent] = useState('2019-02-01');
  const [momentsOpen, setMomentsOpen] = useState(true);
  const [albumOpen, setAlbumOpen] = useState(true);

  return (
    <section
      aria-labelledby='lab-ticket-title'
      data-atlas-card=''
      className='atlas-card atlas-fields group relative grid h-[44rem] w-full max-w-[56rem] grid-cols-[6.5rem_minmax(0,1fr)] grid-rows-[minmax(0,1fr)] overflow-hidden text-colour4 nophone:grid-cols-[15rem_minmax(0,1fr)]'
    >
      {/* The stub: the poster, the editor's "Been there?" and "First went", the guide */}
      <aside className='grid min-h-0 grid-rows-[minmax(0,1fr)_auto] gap-4 overflow-hidden border-r border-dashed border-atlas-gold-muted p-2 nophone:p-4'>
        <div className='-m-2 grid min-h-0 content-start justify-items-center gap-4 overflow-y-auto p-2'>
          <figure className='grid w-full gap-1'>
            <CountryTicketPoster code='IN' countryName='India' />
          </figure>
          <div className='grid w-full items-start gap-3 [&_.app-select]:py-1 [&_input]:py-1'>
            <FormField id='lab-ticket-status' label='Been there?' className='grid gap-y-1'>
              <PlainOptionSelect value={status} onChange={(e) => setStatus(e.target.value)} options={STATUS_OPTIONS} />
            </FormField>
            <FormField id='lab-ticket-first-went' label='First went' className='grid gap-y-1'>
              <TextInput type='date' name='firstWent' value={firstWent} onChange={(e) => setFirstWent(e.target.value)} />
            </FormField>
          </div>
        </div>
        <Link
          to={countryPagePath('india')}
          className='btn-paper w-full grid-flow-col justify-center gap-2 text-center [grid-auto-columns:minmax(0,max-content)] [--btn-leading:1.25rem] [--btn-pad-x:0.5rem] [--btn-pad-y:0.25rem] [--btn-size:0.9375rem]'
        >
          <FaBookOpen aria-hidden='true' className='hidden h-4 w-4 self-center nophone:block' />
          Country guide
        </Link>
      </aside>

      <div className='grid min-h-0 min-w-0 grid-rows-[auto_auto_minmax(0,1fr)]'>
        <header className={`paper-aged grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 py-4 pl-5 pr-4 sideways:py-2 ${HEADER_AREAS}`}>
          <div className='text-2xs uppercase tracking-xl text-atlas-gold [grid-area:kicker] sideways:hidden'>
            <p className='grid grid-cols-reg items-center justify-start gap-2'>
              <PlaceBadgeIcon code='IN' className='h-7 w-7 -rotate-6 drop-shadow-md' />
              <span>Asia</span>
            </p>
          </div>
          <h2
            id='lab-ticket-title'
            lang='hi'
            className='break-words pt-0.5 text-2xl font-bold uppercase leading-none tracking-wider text-atlas-title [grid-area:title] [text-shadow:0_2px_8px_var(--atlas-shadow)] md:text-3xl lg:text-4xl sideways:pt-0 sideways:text-xl'
          >
            भारत
          </h2>
          <div className='pt-1 text-sm font-medium [grid-area:subtitle]'>0 of 36 states visited</div>
          <div className='grid grid-flow-col items-center gap-3 [grid-area:actions]'>
            <button type='button' aria-label='Open India on its own map' className={OPEN_COUNTRY_CLASS}>
              <FaMapMarkedAlt aria-hidden='true' className='self-center' />
              <span className='phone:sr-only'>Open country</span>
            </button>
            <CloseStamp label='Close India' onClick={NOTHING} smallUntilLg />
          </div>
        </header>
        <span aria-hidden='true' className='atlas-rule mx-5 h-px' />

        <div className='grid content-start gap-4 overflow-y-auto px-5 py-4'>
          {/* The row of buttons */}
          <div className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)_auto_auto] items-center gap-x-2 gap-y-4'>
            <div className='grid'>
              <MapActionButton quiet>
                <FaPlay aria-hidden='true' className='self-center text-sm' />
                <span>Play slideshow</span>
              </MapActionButton>
            </div>
            <div className='grid'>
              <MapIconButton quiet label='Add photos'>
                <FaCamera aria-hidden='true' />
              </MapIconButton>
            </div>
            <div className='grid'>
              <MapActionButton>Plan a trip</MapActionButton>
            </div>
            <div className='grid'>
              <MapIconButton quiet label='Notes'>
                <FaPen aria-hidden='true' />
              </MapIconButton>
            </div>
            <div className='grid'>
              <MapIconButton quiet label='Go to the landmarks'>
                <FaLandmark aria-hidden='true' />
              </MapIconButton>
            </div>
          </div>

          {/* Moments */}
          <section className='grid pt-4' aria-labelledby='lab-ticket-moments'>
            <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-3 gap-x-4'>
              <div className='col-start-1 row-start-1 grid gap-2'>
                <TicketFoldHeading
                  id='lab-ticket-moments'
                  label='Moments'
                  open={momentsOpen}
                  onToggle={() => setMomentsOpen(!momentsOpen)}
                  controls='lab-ticket-moments-body'
                />
              </div>
              <div id='lab-ticket-moments-body' className='contents' hidden={!momentsOpen}>
                <div className='col-start-2 row-start-1 grid self-start'>
                  <MapIconButton quiet label='Add a moment'>
                    <FaPlus aria-hidden='true' />
                  </MapIconButton>
                </div>
                <ul className='col-span-full grid gap-3'>
                  <li>
                    <article
                      aria-labelledby='lab-ticket-moment'
                      className='paper-aged relative grid grid-cols-reg items-start gap-x-3 gap-y-2.5 border-2 border-dashed border-poster-brown/60 p-3'
                    >
                      <MomentStamp kind='MEAL' />
                      <div className='grid min-w-0 gap-1.5'>
                        <h4 id='lab-ticket-moment' className='break-words pe-19 font-travel text-lg uppercase leading-tight tracking-wide text-poster-red-deep'>
                          Langar at the Golden Temple
                        </h4>
                        <p className='text-xs opacity-80'>A meal to remember · 14 Feb 2019 · Golden Temple</p>
                        <p className='text-xs opacity-80'>On India: the Golden Triangle and Amritsar</p>
                      </div>
                      <div className='absolute right-3 top-3 grid grid-flow-col gap-1.5'>
                        <MapIconButton quiet small label='Edit Langar at the Golden Temple'>
                          <FaPen aria-hidden='true' />
                        </MapIconButton>
                        <MapIconButton danger small label='Delete Langar at the Golden Temple'>
                          <FaTrashAlt aria-hidden='true' />
                        </MapIconButton>
                      </div>
                    </article>
                  </li>
                </ul>
              </div>
            </div>
          </section>

          {/* Album */}
          <section className='grid gap-2' aria-labelledby='lab-ticket-album'>
            <TicketFoldHeading id='lab-ticket-album' label='Album' open={albumOpen} onToggle={() => setAlbumOpen(!albumOpen)} controls='lab-ticket-album-body' />
            <div id='lab-ticket-album-body' className='grid gap-3' hidden={!albumOpen}>
              <div className='grid justify-items-start'>
                <button type='button' className='text-sm font-medium underline underline-offset-2'>
                  Rearrange photos
                </button>
              </div>
              <ul className='grid grid-cols-3 gap-0'>
                {PHOTOS.map((slug) => (
                  <li key={slug} className='grid aspect-square overflow-hidden bg-poster-ink/10'>
                    <img src={`/seed-photos/${slug}/thumb.webp`} alt='' loading='lazy' className='h-full w-full object-cover' />
                  </li>
                ))}
              </ul>
            </div>
          </section>
        </div>
      </div>

      <span aria-hidden='true' className={`${PUNCH} -top-2.5`} />
      <span aria-hidden='true' className={`${PUNCH} -bottom-2.5`} />
    </section>
  );
}

export default LabCountryTicket;
