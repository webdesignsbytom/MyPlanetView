import React, { useState } from 'react';
// Icons
import { FaBinoculars, FaCalendarAlt, FaCheck, FaImages, FaMapMarkerAlt, FaPen, FaPlus, FaQuoteLeft, FaShareAlt, FaUndo, FaUserFriends } from 'react-icons/fa';
// Styles: the postmarks' inks
import '@/styles/prints.css';
// Components
import Button from '@/components/common/Button';
import CloseStamp from '@/components/common/CloseStamp';
import Postmark from '@/components/common/Postmark';
import OneShotHero from '@/components/oneShots/OneShotHero';
import OneShotPhotoBar from '@/components/oneShots/OneShotPhotoBar';
import OneShotPicture from '@/components/oneShots/OneShotPicture';
import OneShotTickDetails from '@/components/oneShots/OneShotTickDetails';
// Utils
import * as PHOTO_DATA from '@/utils/oneShots/oneShotPhotos';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { oneShotTicket } from '@/utils/oneShots/oneShotTicket';
import { PHOTO_CHOSEN_RING, PHOTO_FRAME } from '@/utils/photos/photoTile';

const NOTHING = () => {};
// "Take it off" in the dialog as it is now says why nothing happened
const NOT_HERE = () => {
  const error = new Error('lab');
  error.friendlyMessage = 'Nothing is taken off here: this is the design lab.';
  throw error;
};
const MAX = 5;
// Words over a photo keep a soft dark edge, as the hero's
const ON_PHOTO = '[text-shadow:0_1px_4px_var(--photo-stage)]';
const SMALL_CAPS = 'text-[0.7rem] font-semibold uppercase tracking-[0.15em] text-atlas-gold';

const info = (key) => oneShotPhotoInfo(PHOTO_DATA, key);
// Stand-ins for the map's own photos: the items' Commons photos
const ownPhoto = (key) => {
  const photo = info(key);
  return { id: key, thumbUrl: photo?.webp, displayUrl: photo?.webp };
};

// The two ticks each design is drawn for: the user's picture (the rhino, here with three photos,
// who saw it and a note) and one just ticked (the lion: no photos of yours yet, no note)
const SAMPLES = {
  photos: {
    name: 'Rhino',
    kicker: 'Wildlife · On safari',
    seen: 'Seen',
    when: '13 Sept 2016',
    day: '13 Sep 2016',
    dayShort: '13 Sep',
    year: '2016',
    where: 'Tanzania',
    code: 'TZ',
    who: ['Sam', 'Jo'],
    note: 'Two black rhinos in the crater.',
    tick: { seenOn: '2016-09-13', datePrecision: 'DAY', countryCode: 'TZ', notes: 'Two black rhinos in the crater.' },
    photo: info('rhino'),
    own: [ownPhoto('rhino'), ownPhoto('african-buffalo'), ownPhoto('great-migration')],
  },
  none: {
    name: 'Lion',
    kicker: 'Wildlife · On safari',
    seen: 'Seen',
    when: 'June 2019',
    day: 'Jun 2019',
    dayShort: 'Jun',
    year: '2019',
    where: 'Kenya',
    code: 'KE',
    who: [],
    note: '',
    tick: { seenOn: '2019-06-01', datePrecision: 'MONTH', countryCode: 'KE', notes: '' },
    photo: info('lion'),
    own: [],
  },
};

// The dialog's frame as Modal draws it on the map: the gold-edged card, its close stamp in the corner
function Frame({ wide = false, narrow = false, children }) {
  const width = narrow ? 'max-w-[21rem]' : wide ? 'max-w-4xl' : 'max-w-lg';
  return (
    <div className={`atlas-card atlas-fields relative grid w-full content-start overflow-hidden ${width}`}>
      <div className='absolute right-3 top-3 z-10 grid'>
        <CloseStamp label='Close' onClick={NOTHING} />
      </div>
      {children}
    </div>
  );
}

// The photo showing: the one of yours pressed, else the item's own
function Picture({ sample, shown }) {
  const own = sample.own[shown];
  return own ? (
    <img src={own.displayUrl} alt='' className='absolute inset-0 block h-full w-full object-cover' />
  ) : (
    <OneShotPicture photo={sample.photo} className='absolute inset-0 h-full w-full' />
  );
}

// The Commons photo's credit, which its licence asks for, only while it's the one showing
function Credit({ sample, className = '' }) {
  if (sample.own.length || !sample.photo) return null;
  const { photo } = sample;
  return (
    <p className={`text-xs leading-snug [overflow-wrap:anywhere] ${className}`}>
      Photo:{' '}
      <a href={photo.source} target='_blank' rel='noopener noreferrer' className='underline underline-offset-2'>
        {photo.author}
      </a>
      {photo.licence ? `, ${photo.licence}` : ''}
    </p>
  );
}

const Seal = () => (
  <span aria-hidden='true' className='atlas-seal grid size-5 place-items-center text-[0.6rem]'>
    <FaCheck />
  </span>
);

const Name = ({ sample, className = '' }) => <p className={`font-atlas font-bold uppercase leading-tight tracking-wide [overflow-wrap:anywhere] ${className}`}>{sample.name}</p>;

// The name and list over a photo's top, on a shade fading into it (the hero's, without the seen line)
const TopWords = ({ sample }) => (
  <div className={`relative grid content-start gap-1 bg-linear-to-b from-photo-stage/80 via-photo-stage/40 to-transparent pt-4 pr-16 pb-10 pl-5 ${ON_PHOTO}`}>
    <Name sample={sample} className='text-2xl' />
    <p className='text-xs font-semibold uppercase tracking-[0.15em] text-(--atlas-gold)'>{sample.kicker}</p>
  </div>
);

// A photo of yours, a press showing it at the top
function Thumb({ photo, i, shown, onShow }) {
  return (
    <button
      type='button'
      aria-pressed={i === shown}
      onClick={() => onShow(i)}
      className={`relative grid aspect-square w-full overflow-hidden border-2 ${PHOTO_FRAME} shadow-paper ${i === shown ? PHOTO_CHOSEN_RING : 'hover:ring-2 hover:ring-atlas-gold-muted'}`}
    >
      {photo.thumbUrl ? <img src={photo.thumbUrl} alt='' loading='lazy' className='h-full w-full object-cover' /> : null}
      <span className='sr-only'>{`Show photo ${i + 1}`}</span>
    </button>
  );
}

// Room for another photo: a dashed frame with a plus
const AddSlot = () => (
  <button
    type='button'
    onClick={NOTHING}
    className='grid aspect-square w-full place-items-center rounded-sm border-2 border-dashed border-atlas-gold-muted/60 text-atlas-gold hover:border-atlas-gold'
  >
    <FaPlus aria-hidden='true' />
    <span className='sr-only'>Add a photo</span>
  </button>
);

// The photos as five frames, the empty ones dashed
function Slots({ sample, shown, onShow }) {
  const free = MAX - sample.own.length;
  return (
    <div className='grid gap-2'>
      <p className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2'>
        <span className={SMALL_CAPS}>Your photos</span>
        <span className='text-xs text-atlas-muted'>{sample.own.length ? `${sample.own.length} of ${MAX}` : `None yet · up to ${MAX}`}</span>
      </p>
      <ul className='grid grid-cols-5 gap-2' aria-label='Your photos of it'>
        {sample.own.map((photo, i) => (
          <li key={photo.id} className='grid'>
            <Thumb photo={photo} i={i} shown={shown} onShow={onShow} />
          </li>
        ))}
        {Array.from({ length: free }, (_, i) => (
          <li key={`free-${i}`} className='grid'>
            <AddSlot />
          </li>
        ))}
      </ul>
    </div>
  );
}

// The seen line as a gold rubber stamp: the place over its top, the day under it, "Seen" in its
// middle; `className` places and sizes it
const SeenStamp = ({ sample, id, className = '' }) => (
  <div aria-hidden='true' className={`absolute z-[1] grid -rotate-12 place-items-center rounded-full bg-atlas-panel/90 p-1 shadow-paper ${className}`}>
    <Postmark
      id={id}
      top={sample.where.toUpperCase()}
      bottom={sample.day.toUpperCase()}
      middle={
        <text x='100' y='108' textAnchor='middle' fill='currentColor' className='font-atlas' fontSize='24' fontWeight='700' letterSpacing='2'>
          {sample.seen.toUpperCase()}
        </text>
      }
      className='w-full text-atlas-gold-bright'
    />
  </div>
);

// The pass's route: the day and the place as its From and To
const Route = ({ sample }) => (
  <div className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3 text-center'>
    <div className='grid gap-0.5'>
      <p className={SMALL_CAPS}>{sample.seen}</p>
      <p className='font-atlas text-2xl font-bold'>{sample.dayShort}</p>
      <p className='text-sm text-atlas-muted'>{sample.year}</p>
    </div>
    <FaBinoculars aria-hidden='true' className='text-xl text-atlas-gold' />
    <div className='grid gap-0.5'>
      <p className={SMALL_CAPS}>Where</p>
      <p className='font-atlas text-2xl font-bold'>{sample.code}</p>
      <p className='text-sm text-atlas-muted'>{sample.where}</p>
    </div>
  </div>
);

// The pass's perforation, punched at both ends through to the dark behind
const NOTCH = 'absolute top-0 size-6 rounded-full border border-atlas-gold bg-photo-stage';
const Perforation = () => (
  <div aria-hidden='true' className='relative grid h-6 items-center px-6'>
    <span className='border-t-2 border-dashed border-atlas-gold-muted/70' />
    <span className={`${NOTCH} -left-3`} />
    <span className={`${NOTCH} -right-3`} />
  </div>
);

// The photos as a strip of small prints, one dashed frame after them while there's room; `fit`
// lets the prints shrink to fit beside something
function Strip({ sample, shown, onShow, fit = false }) {
  if (!sample.own.length) {
    return (
      <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3'>
        <FaImages aria-hidden='true' className='text-xl text-atlas-gold' />
        <p className='text-sm'>{`None of yours yet: up to ${MAX}.`}</p>
        <Button quiet small onClick={NOTHING}>
          <FaPlus aria-hidden='true' className='self-center text-xs' />
          <span>Add</span>
        </Button>
      </div>
    );
  }
  return (
    <ul className={`grid grid-flow-col justify-start gap-2 ${fit ? 'auto-cols-[minmax(0,4rem)]' : 'auto-cols-[4rem]'}`} aria-label='Your photos of it'>
      {sample.own.map((photo, i) => (
        <li key={photo.id} className='grid'>
          <Thumb photo={photo} i={i} shown={shown} onShow={onShow} />
        </li>
      ))}
      {sample.own.length < MAX ? (
        <li className='grid'>
          <AddSlot />
        </li>
      ) : null}
    </ul>
  );
}

// Who saw it, as a line
const WhoLine = ({ sample, className = '' }) =>
  sample.who.length ? (
    <p className={`grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-2 text-sm ${className}`}>
      <span className={SMALL_CAPS}>Who saw it</span>
      <span>{sample.who.join(', ')}</span>
    </p>
  ) : null;

// The note in italics after a gold quote mark
const Note = ({ sample }) =>
  sample.note ? (
    <p className='grid grid-cols-[auto_minmax(0,1fr)] gap-3 italic'>
      <FaQuoteLeft aria-hidden='true' className='text-atlas-gold' />
      <span>{sample.note}</span>
    </p>
  ) : null;

// The buttons: three in a row (one under another on a phone), or Edit and Share with "Take it off"
// small under them (`pair`); `icons` gives "Take it off" one too
function Actions({ narrow, pair = false, icons = false }) {
  const edit = (
    <Button onClick={NOTHING}>
      <FaPen aria-hidden='true' className='self-center text-sm' />
      <span>Edit</span>
    </Button>
  );
  const share = (
    <Button quiet onClick={NOTHING}>
      <FaShareAlt aria-hidden='true' className='self-center text-sm' />
      <span>Share</span>
    </Button>
  );
  if (pair) {
    return (
      <div className='grid gap-3'>
        <div className={`grid gap-2 ${narrow ? '' : 'grid-cols-2'}`}>
          {edit}
          {share}
        </div>
        <div className='grid justify-self-center'>
          <Button quiet small onClick={NOTHING}>
            Take it off
          </Button>
        </div>
      </div>
    );
  }
  return (
    <div className={`grid gap-2 ${narrow ? '' : 'grid-cols-3'}`}>
      {edit}
      {share}
      <Button quiet onClick={NOTHING}>
        {icons ? <FaUndo aria-hidden='true' className='self-center text-sm' /> : null}
        <span>Take it off</span>
      </Button>
    </div>
  );
}

// 1. The dialog as it is now, from its own parts
function NowDesign({ sample, kind, shown, onShow, narrow }) {
  return (
    <Frame narrow={narrow}>
      <div className='grid gap-4 px-5 pb-6'>
        <div className='relative -mx-5 grid'>
          <OneShotHero
            titleId={`lab-one-shot-${kind}`}
            name={sample.name}
            kicker={sample.kicker}
            ticked
            tickText={`${sample.seen}: ${sample.when}, in ${sample.where}`}
            photo={sample.photo}
            ownPhoto={sample.own[shown] || null}
            ownAlt={`Photo ${shown + 1} of ${sample.own.length}: ${sample.name}`}
            ownCount={sample.own.length}
            stamp={{ ...oneShotTicket(sample.tick).stamp, word: sample.seen }}
            bar={<OneShotPhotoBar photos={sample.own} shown={shown} onShow={onShow} onAdd={NOTHING} />}
          />
        </div>
        <OneShotTickDetails
          list='WILDLIFE'
          tick={sample.tick}
          travellerNames={sample.who}
          onEdit={NOTHING}
          onRemove={NOT_HERE}
          onShare={NOTHING}
        />
      </div>
    </Frame>
  );
}

// 2. Sighting log: the facts side by side on the lighter strip, five photo frames
function LogDesign({ sample, shown, onShow, narrow }) {
  const facts = [
    { key: 'when', icon: FaCalendarAlt, label: sample.seen, value: sample.when },
    { key: 'where', icon: FaMapMarkerAlt, label: 'Where', value: sample.where },
    sample.who.length ? { key: 'who', icon: FaUserFriends, label: 'Who saw it', value: sample.who.join(', ') } : null,
  ].filter(Boolean);
  const three = facts.length === 3;
  return (
    <Frame narrow={narrow}>
      <div className='relative grid aspect-video grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'>
        <Picture sample={sample} shown={shown} />
        <TopWords sample={sample} />
        <Credit sample={sample} className={`relative row-start-3 bg-linear-to-t from-photo-stage/80 to-transparent px-5 pt-6 pb-2 ${ON_PHOTO}`} />
        <div aria-hidden='true' className='atlas-rule absolute inset-x-0 bottom-0 h-px' />
      </div>
      {/* Hairlines between the facts: the strip's gaps over a muted gold */}
      <dl className={`grid gap-px bg-atlas-gold-muted/30 ${three && !narrow ? 'grid-cols-3' : 'grid-cols-2'}`}>
        {facts.map((fact) => {
          const Icon = fact.icon;
          return (
            <div key={fact.key} className={`grid content-start justify-items-center gap-1 bg-atlas-raised px-3 py-3 text-center ${three && narrow && fact.key === 'who' ? 'col-span-2' : ''}`}>
              <dt className='grid justify-items-center gap-1'>
                <Icon aria-hidden='true' className='text-atlas-gold' />
                <span className={SMALL_CAPS}>{fact.label}</span>
              </dt>
              <dd className='text-sm [overflow-wrap:anywhere]'>{fact.value}</dd>
            </div>
          );
        })}
      </dl>
      <div className='grid gap-5 px-5 pt-5 pb-6'>
        <Note sample={sample} />
        <Slots sample={sample} shown={shown} onShow={onShow} />
        <Actions narrow={narrow} pair />
      </div>
    </Frame>
  );
}

// 3. Stamped: the seen line as a gold rubber stamp over the photo's foot
function StampDesign({ sample, kind, shown, onShow, narrow }) {
  return (
    <Frame narrow={narrow}>
      <div className='relative grid'>
        <div className='relative grid aspect-[4/3] grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'>
          <Picture sample={sample} shown={shown} />
          <TopWords sample={sample} />
          <Credit sample={sample} className={`relative row-start-3 bg-linear-to-t from-photo-stage/80 to-transparent pt-6 pr-36 pb-2 pl-5 ${ON_PHOTO}`} />
          <div aria-hidden='true' className='atlas-rule absolute inset-x-0 bottom-0 h-px' />
        </div>
        {/* The stamp, pressed half on the photo, half on the card */}
        <SeenStamp sample={sample} id={`lab-one-shot-stamp-${kind}`} className='-bottom-14 right-4 size-32' />
      </div>
      <div className='grid gap-5 px-5 pt-5 pb-6'>
        <div className={`grid min-h-16 content-start gap-2 ${narrow ? 'pt-12' : 'pr-36'}`}>
          <p className='font-atlas text-lg'>{`${sample.seen} in ${sample.where}, ${sample.when}`}</p>
          <WhoLine sample={sample} />
          <Note sample={sample} />
        </div>
        <div className='grid gap-2'>
          <p className={SMALL_CAPS}>{`Your photos · ${sample.own.length}/${MAX}`}</p>
          <Strip sample={sample} shown={shown} onShow={onShow} />
        </div>
        <Actions narrow={narrow} />
      </div>
    </Frame>
  );
}

// 4. Sighting pass: the sign-in pages' pass, with a stub behind a perforation
function PassDesign({ sample, shown, onShow, narrow }) {
  return (
    <Frame narrow={narrow}>
      <div className='relative grid aspect-[2/1] grid-rows-[minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'>
        <Picture sample={sample} shown={shown} />
        <Credit sample={sample} className={`relative row-start-2 bg-linear-to-t from-photo-stage/80 to-transparent px-5 pt-6 pb-2 ${ON_PHOTO}`} />
        <div aria-hidden='true' className='atlas-rule absolute inset-x-0 bottom-0 h-px' />
      </div>
      <div className='grid gap-4 px-6 pt-5 pb-5 text-center'>
        <p className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3'>
          <span aria-hidden='true' className='h-px bg-atlas-gold-muted' />
          <span className={SMALL_CAPS}>{sample.kicker}</span>
          <span aria-hidden='true' className='h-px bg-atlas-gold-muted' />
        </p>
        <div className='grid gap-2'>
          <Name sample={sample} className='text-3xl tracking-[0.12em] text-atlas-title' />
          <span aria-hidden='true' className='atlas-rule h-px' />
        </div>
        <Route sample={sample} />
        {sample.who.length ? <p className='text-sm'>{`With ${sample.who.join(' and ')}`}</p> : null}
        {sample.note ? <p className='italic'>{`“${sample.note}”`}</p> : null}
      </div>
      <Perforation />
      <div className='grid gap-4 px-6 pt-3 pb-6'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-end gap-4'>
          <div className='grid gap-2'>
            <p className={SMALL_CAPS}>{`Your photos · ${sample.own.length}/${MAX}`}</p>
            <ul className={`grid gap-1.5 ${narrow ? 'grid-cols-3' : 'grid-cols-5'}`} aria-label='Your photos of it'>
              {sample.own.map((photo, i) => (
                <li key={photo.id} className='grid'>
                  <Thumb photo={photo} i={i} shown={shown} onShow={onShow} />
                </li>
              ))}
              {sample.own.length < MAX ? (
                <li className='grid'>
                  <AddSlot />
                </li>
              ) : null}
            </ul>
          </div>
          <div className='grid justify-items-end gap-1'>
            <span aria-hidden='true' className='atlas-barcode h-8 w-16' />
            <span className='text-[0.6rem] tracking-[0.2em] text-atlas-muted'>{`${sample.code}·${sample.year}`}</span>
          </div>
        </div>
        <Actions narrow={narrow} />
      </div>
    </Frame>
  );
}

// 5. Photos first: the words at the photo's foot, the strip of photos joined under it
function GalleryDesign({ sample, shown, onShow, narrow }) {
  return (
    <Frame narrow={narrow}>
      <div className='relative grid aspect-[4/3] grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'>
        <Picture sample={sample} shown={shown} />
        <div className='relative grid justify-items-start p-4'>
          {sample.own.length > 1 ? <span className='rounded-full bg-photo-stage/70 px-3 py-1 text-xs'>{`${shown + 1} / ${sample.own.length}`}</span> : null}
        </div>
        <div className={`relative row-start-3 grid gap-1 bg-linear-to-t from-photo-stage/90 via-photo-stage/55 to-transparent px-5 pt-14 pb-4 ${ON_PHOTO}`}>
          <p className='text-xs font-semibold uppercase tracking-[0.15em] text-(--atlas-gold)'>{sample.kicker}</p>
          <Name sample={sample} className='text-3xl' />
          <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm'>
            <Seal />
            <span>{`${sample.seen}: ${sample.when}, in ${sample.where}`}</span>
          </p>
          <Credit sample={sample} className='pt-1 opacity-90' />
        </div>
      </div>
      <div className='grid border-y border-atlas-gold-muted/50 bg-atlas-raised px-5 py-3'>
        <Strip sample={sample} shown={shown} onShow={onShow} />
      </div>
      <div className='grid gap-4 px-5 pt-5 pb-6'>
        <WhoLine sample={sample} />
        <Note sample={sample} />
        <Actions narrow={narrow} icons />
      </div>
    </Frame>
  );
}

// 6. Postcard home: the note on a cream postcard with its stamp and postmark
function PostcardDesign({ sample, kind, shown, onShow, narrow }) {
  const ADDRESS_LABEL = 'text-[0.65rem] font-semibold uppercase tracking-[0.15em] text-(--atlas-red)';
  return (
    <Frame narrow={narrow}>
      <div className='relative grid aspect-video grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'>
        <Picture sample={sample} shown={shown} />
        <TopWords sample={sample} />
        <Credit sample={sample} className={`relative row-start-3 bg-linear-to-t from-photo-stage/80 to-transparent px-5 pt-6 pb-2 ${ON_PHOTO}`} />
        <div aria-hidden='true' className='atlas-rule absolute inset-x-0 bottom-0 h-px' />
      </div>
      <div className='grid gap-5 px-5 pt-5 pb-6'>
        <div className={`grid gap-4 rounded-md bg-(--atlas-paper) p-4 text-(--atlas-panel) shadow-paper ${narrow ? '' : 'grid-cols-[minmax(0,1fr)_1px_9.5rem]'}`}>
          <div className='grid content-between gap-3'>
            <p className={`font-atlas text-lg leading-snug italic ${sample.note ? '' : 'opacity-60'}`}>{sample.note || 'No note on it yet.'}</p>
            {sample.who.length ? <p className='text-sm'>{`With ${sample.who.join(' and ')}`}</p> : null}
          </div>
          {narrow ? null : <span aria-hidden='true' className='bg-(--atlas-gold-muted)/60' />}
          <div className='grid content-start gap-3'>
            {/* The postage stamp: the item's own picture, perforated, a postmark over its corner */}
            <div aria-hidden='true' className='relative grid justify-items-end pb-4'>
              <div className='grid w-20 border-4 border-dotted border-photo-white bg-photo-white bg-clip-padding p-0.5 shadow-paper'>
                <OneShotPicture photo={sample.photo} className='aspect-[4/5] w-full' />
              </div>
              <Postmark
                id={`lab-one-shot-postmark-${kind}`}
                top={sample.where.toUpperCase()}
                bottom={sample.day.toUpperCase()}
                middle='compass'
                className='postmark-red absolute right-12 -bottom-2 w-24 -rotate-12'
              />
            </div>
            <dl className='grid gap-2 text-sm'>
              <div className='grid gap-0.5 border-b border-dashed border-(--atlas-gold-muted) pb-1'>
                <dt className={ADDRESS_LABEL}>{sample.seen}</dt>
                <dd>{sample.when}</dd>
              </div>
              <div className='grid gap-0.5 border-b border-dashed border-(--atlas-gold-muted) pb-1'>
                <dt className={ADDRESS_LABEL}>Where</dt>
                <dd>{sample.where}</dd>
              </div>
            </dl>
          </div>
        </div>
        <Slots sample={sample} shown={shown} onShow={onShow} />
        <Actions narrow={narrow} />
      </div>
    </Frame>
  );
}

// 7. Side by side: the photos on the left, the words on the right
function SplitDesign({ sample, shown, onShow, narrow }) {
  const rows = [
    { key: 'when', icon: FaCalendarAlt, label: sample.seen, value: sample.when },
    { key: 'where', icon: FaMapMarkerAlt, label: 'Where', value: sample.where },
    sample.who.length ? { key: 'who', icon: FaUserFriends, label: 'Who saw it', value: sample.who.join(', ') } : null,
  ].filter(Boolean);
  return (
    <Frame wide narrow={narrow}>
      <div className={`grid ${narrow ? '' : 'grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)]'}`}>
        <div className='grid content-start'>
          <div className='relative grid aspect-[4/3] grid-rows-[minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'>
            <Picture sample={sample} shown={shown} />
            <Credit sample={sample} className={`relative row-start-2 bg-linear-to-t from-photo-stage/80 to-transparent px-5 pt-6 pb-2 ${ON_PHOTO}`} />
          </div>
          <div className='grid border-t border-atlas-gold-muted/50 bg-atlas-raised px-4 py-3'>
            <Strip sample={sample} shown={shown} onShow={onShow} />
          </div>
        </div>
        <div className={`grid content-start gap-4 px-6 py-6 ${narrow ? '' : 'border-l border-atlas-gold-muted/50'}`}>
          <div className='grid gap-1 pr-14'>
            <p className={SMALL_CAPS}>{sample.kicker}</p>
            <Name sample={sample} className='text-3xl text-atlas-title' />
          </div>
          <span aria-hidden='true' className='atlas-rule h-px' />
          <dl className='grid'>
            {rows.map((row) => {
              const Icon = row.icon;
              return (
                <div key={row.key} className='grid grid-cols-[8rem_minmax(0,1fr)] items-baseline gap-3 border-b border-atlas-gold-muted/30 py-2.5'>
                  <dt className={`grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 ${SMALL_CAPS}`}>
                    <Icon aria-hidden='true' className='text-sm' />
                    <span>{row.label}</span>
                  </dt>
                  <dd className='[overflow-wrap:anywhere]'>{row.value}</dd>
                </div>
              );
            })}
          </dl>
          <Note sample={sample} />
          <Actions narrow={narrow} pair />
        </div>
      </div>
    </Frame>
  );
}

// 8. Stamped ticket (22 Dec 2026, the user's pick: "i like option 1. i like the photo bar from 5.
// i like the seen stamp from 3. and the ticket style from 4"): the dialog as it is now, the gold
// stamp over the photo's foot for its seen line, the photo bar joined under the photo, and the
// rest as the pass, a perforation before its stub
function TicketDesign({ sample, kind, shown, onShow, narrow }) {
  return (
    <Frame narrow={narrow}>
      <div className='relative grid'>
        <div className='relative grid aspect-[4/3] grid-rows-[auto_minmax(0,1fr)_auto] overflow-hidden bg-photo-stage text-(--atlas-cream)'>
          <Picture sample={sample} shown={shown} />
          <TopWords sample={sample} />
          <Credit sample={sample} className={`relative row-start-3 bg-linear-to-t from-photo-stage/80 to-transparent pt-6 pb-2 pl-5 ${narrow ? 'pr-28' : 'pr-40'} ${ON_PHOTO}`} />
        </div>
        {/* Over the photo's corner on a phone; wider, hanging over the photo bar's empty end */}
        <SeenStamp sample={sample} id={`lab-one-shot-stamp-${kind}`} className={narrow ? 'right-3 bottom-3 size-24' : '-bottom-12 right-4 size-32'} />
      </div>
      <div className={`grid border-y border-atlas-gold-muted/50 bg-atlas-raised py-3 pl-5 ${narrow ? 'pr-5' : 'pr-40'}`}>
        <Strip sample={sample} shown={shown} onShow={onShow} fit />
      </div>
      <div className='grid gap-4 px-6 pt-5 pb-5 text-center'>
        <Route sample={sample} />
        {sample.who.length ? <p className='text-sm'>{`With ${sample.who.join(' and ')}`}</p> : null}
        {sample.note ? <p className='italic'>{`“${sample.note}”`}</p> : null}
      </div>
      <Perforation />
      <div className='grid gap-4 px-6 pt-3 pb-6'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4'>
          <p className={SMALL_CAPS}>Life’s One Shots</p>
          <div className='grid justify-items-end gap-1'>
            <span aria-hidden='true' className='atlas-barcode h-8 w-16' />
            <span className='text-[0.6rem] tracking-[0.2em] text-atlas-muted'>{`${sample.code}·${sample.year}`}</span>
          </div>
        </div>
        <Actions narrow={narrow} />
      </div>
    </Frame>
  );
}

const DESIGNS = {
  now: NowDesign,
  log: LogDesign,
  stamp: StampDesign,
  pass: PassDesign,
  gallery: GalleryDesign,
  postcard: PostcardDesign,
  split: SplitDesign,
  ticket: TicketDesign,
};

/**
 * Dev only (the design lab): a ticked One Shot's dialog drawn as design `design`
 * (utils/designLab/oneShotDetailOptions.js) for the tick `kind` ('photos': the rhino with three
 * photos of yours, who saw it and a note; 'none': the lion just ticked), as wide as a phone when
 * `narrow`. Its photos can be pressed; its buttons do nothing.
 */
function OneShotDetailSample({ design, kind, narrow = false }) {
  const [shown, setShown] = useState(0);
  const Design = DESIGNS[design] || NowDesign;
  return (
    <div className='grid w-full' data-lab-one-shot-sample={kind}>
      <Design sample={SAMPLES[kind]} kind={`${design}-${kind}`} shown={shown} onShow={setShown} narrow={narrow} />
    </div>
  );
}

export default OneShotDetailSample;
