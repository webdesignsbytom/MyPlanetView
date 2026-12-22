import React from 'react';
// Icons
import { FaCheck, FaLandmark, FaPassport } from 'react-icons/fa';
// Styles: the postmarks' inks
import '@/styles/prints.css';
// Components
import Button from '@/components/common/Button';
import CloseStamp from '@/components/common/CloseStamp';
import Postmark from '@/components/common/Postmark';
import EntryStamp from '@/components/passport/EntryStamp';
import LandmarkStamp from '@/components/passport/LandmarkStamp';
import LoadingVehicle from '@/components/map/LoadingVehicle';
// Utils
import { countryCelebrationText } from '@/utils/map/celebrations';

const NOTHING = () => {};

// The two celebrations each design is drawn for: a country marked visited from its ticket (the
// user's picture: Greenland, undated, none of its 3 landmarks yet) and a landmark ticked "been
// here" (the Eiffel Tower). The numbers are the site's own; the day is today's
const SAMPLES = {
  country: {
    code: 'GL',
    place: 'Greenland',
    kicker: '',
    label: 'New country',
    title: 'You visited Greenland!',
    greeting: 'Greetings from',
    text: countryCelebrationText('Greenland', 'VISITED', false),
    short: 'Its own page is in your passport now, with its entry stamp.',
    stamp: <EntryStamp countryCode='GL' status='VISITED' enteredOn={null} />,
    icon: FaPassport,
    board: { place: 'Greenland', status: 'Landed' },
    facts: [
      { label: 'Destination', value: 'Greenland · GL' },
      { label: 'First went', value: 'Not dated yet' },
      { label: 'Landmarks', value: '0 of 3' },
      { label: 'Passport', value: 'A page of its own' },
    ],
    landmarks: { have: 0, total: 3 },
    progress: '3 landmarks to collect there: tick the ones you’ve seen on its ticket.',
    done: ['A page of its own in your passport, with its entry stamp'],
    next: ['Add the day you first went on its ticket, and the stamp is dated', 'Collect its 3 landmarks: Ilulissat Icefjord, Kujataa and Aasivissuit–Nipisat'],
  },
  landmark: {
    code: 'FR',
    place: 'France',
    kicker: 'Been here!',
    label: 'Been here!',
    title: 'Eiffel Tower',
    greeting: 'Wish you were here',
    text: 'Stamped in your passport.',
    short: 'Stamped in your passport, on France’s page.',
    stamp: (
      <LandmarkStamp
        stamp={{ landmarkId: 'lab-eiffel', name: 'Eiffel Tower', isUnesco: false, stampedOn: '2026-12-22', ticked: true, photo: null }}
        countryCode='FR'
      />
    ),
    icon: FaLandmark,
    board: { place: 'Paris', status: 'Been here' },
    facts: [
      { label: 'Destination', value: 'Paris · FR' },
      { label: 'Stamped', value: '22 Dec 2026' },
      { label: 'Landmarks', value: '1 of 48' },
      { label: 'Passport', value: 'France’s page' },
    ],
    landmarks: { have: 1, total: 48 },
    progress: 'Been to 1 of 48 landmarks in France.',
    done: ['Stamped in your passport, on France’s page'],
    next: ['47 more landmarks to collect in France'],
  },
};

// Small spaced capitals, a ticket's printed labels
const LABEL = 'text-2xs uppercase tracking-xl text-atlas-gold-muted';
// The ticket itself, as the map draws it: the atlas's navy card with its thin gold edge
const TICKET = 'ticket-edge relative grid w-full overflow-hidden rounded-xl bg-paper-cream text-colour4 shadow-paper';
// A dashed line just inside the ticket's edge, as the site's tickets have
const INNER_LINE = 'outline-1 outline-offset-[-8px] outline-dashed outline-atlas-gold-muted/70';
// Cream paper (the postcard, the passport page): the site's cream card colours (its --cream-*
// tokens, dark mode's cards), navy words, its own darker gold
const CREAM = 'atlas-tokens-cream relative grid w-full overflow-hidden rounded-xl bg-(--atlas-cream) text-(--atlas-deep) shadow-paper';
// A punched notch where a tear line meets the edge, showing the dimmed page behind
const NOTCH = 'absolute z-10 size-5 rounded-full border border-atlas-gold-muted bg-photo-stage';

/**
 * The stamp, coming down onto the ticket as the celebration's does. `paper`: on cream, in the
 * passport book's own inks (a poster-look island), as its pages have them
 */
function Stamp({ s, className = '', paper = false }) {
  return (
    <div aria-hidden='true' className={`grid motion-safe:animate-stamp-slam ${paper ? 'poster-look' : ''} ${className}`}>
      {s.stamp}
    </div>
  );
}

/** "Open passport" (the quiet button) and "Carry on" (the main one), side by side. */
function Buttons() {
  return (
    <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-2'>
      <Button quiet onClick={NOTHING}>
        Open passport
      </Button>
      <Button onClick={NOTHING}>Carry on</Button>
    </div>
  );
}

/** How many of the place's landmarks: a ring each when there are few, else a gold bar. */
function LandmarkTally({ s, centred = false }) {
  const { have, total } = s.landmarks;
  return (
    <div className={`grid gap-2 ${centred ? 'justify-items-center text-center' : ''}`}>
      {total <= 10 ? (
        <span aria-hidden='true' className='grid grid-flow-col justify-start gap-1.5'>
          {Array.from({ length: total }, (_, i) => (
            <span
              key={i}
              className={`grid size-6 place-items-center rounded-full border-2 text-2xs ${
                i < have ? 'border-atlas-gold bg-atlas-gold text-atlas-deep' : 'border-dashed border-atlas-gold-muted text-atlas-gold-muted'
              }`}
            >
              {i < have ? <FaCheck /> : <FaLandmark />}
            </span>
          ))}
        </span>
      ) : (
        <span aria-hidden='true' className='grid h-2.5 w-full overflow-hidden rounded-full border border-atlas-gold-muted bg-atlas-deep/50'>
          <span className='h-full rounded-full bg-atlas-gold' style={{ width: `${Math.max(4, Math.round((100 * have) / total))}%` }} />
        </span>
      )}
      <p className='text-sm font-medium'>{s.progress}</p>
    </div>
  );
}

// 1. As it is now (CelebrationDialog's ticket)
function NowTicket({ s, titleId }) {
  return (
    <div className={TICKET}>
      <div className='grid content-start gap-4 px-5 pb-5 pt-4'>
        <div className='grid grid-cols-[minmax(0,1fr)_7.5rem] items-start gap-3'>
          <div className='grid content-start gap-2'>
            {s.kicker ? <p className='font-travel text-lg uppercase tracking-wide text-poster-red-deep'>{s.kicker}</p> : null}
            <h3 id={titleId} className='font-travel text-2xl leading-tight text-colour6'>
              {s.title}
            </h3>
            <p className='text-sm'>{s.text}</p>
          </div>
          <div className='grid justify-items-end gap-1'>
            <CloseStamp label='Close' onClick={NOTHING} small />
            <Stamp s={s} className='justify-self-stretch pt-3' />
          </div>
        </div>
        <p className='text-sm font-medium'>{s.progress}</p>
        <Buttons />
      </div>
    </div>
  );
}

// 2. Boarding pass: printed along its top, the facts in dashed boxes, a stub under a tear line
function PassTicket({ s, titleId }) {
  return (
    <div className={`${TICKET} ${INNER_LINE}`}>
      <div className='grid gap-3 px-5 pb-5 pt-4'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-3'>
          <p className={LABEL}>Boarding pass · Arrived</p>
          <span aria-hidden='true' className='atlas-barcode h-5 w-14' />
          <CloseStamp label='Close' onClick={NOTHING} small />
        </div>
        <div className='grid gap-1'>
          {s.kicker ? <p className='text-sm font-semibold uppercase tracking-wider text-atlas-gold-muted'>{s.kicker}</p> : null}
          <h3 id={titleId} className='text-xl font-bold uppercase leading-tight tracking-wide text-atlas-title'>
            {s.title}
          </h3>
        </div>
        <dl className='grid grid-cols-2 gap-2'>
          {s.facts.map((fact) => (
            <div key={fact.label} className='grid gap-0.5 rounded-md border border-dashed border-atlas-gold-muted px-3 py-2'>
              <dt className={LABEL}>{fact.label}</dt>
              <dd className='text-sm font-semibold leading-snug'>{fact.value}</dd>
            </div>
          ))}
        </dl>
      </div>
      <div className='relative grid grid-cols-[7.5rem_minmax(0,1fr)] items-center gap-4 border-t border-dashed border-atlas-gold-muted px-5 pb-5 pt-5'>
        <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5`} />
        <Stamp s={s} />
        <div className='grid content-center gap-3'>
          <p className='text-sm'>{s.short}</p>
          <div className='grid gap-2'>
            <Button quiet small onClick={NOTHING}>
              Open passport
            </Button>
            <Button small onClick={NOTHING}>
              Carry on
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

// 3. Headed as the map's panels: the lighter strip, a gold rule, the stamp large in the middle
function StripTicket({ s, titleId }) {
  const Icon = s.icon;
  return (
    <div className={TICKET}>
      <header className='paper-aged grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 px-5 pb-3 pt-5'>
        <span aria-hidden='true' className='grid size-11 place-items-center rounded-full border-4 border-double border-atlas-gold text-lg text-atlas-gold'>
          <Icon />
        </span>
        <div className='grid gap-0.5'>
          <p className={LABEL}>{s.label}</p>
          <h3 id={titleId} className='text-lg font-bold uppercase leading-tight tracking-wide text-atlas-gold'>
            {s.title}
          </h3>
        </div>
        <CloseStamp label='Close' onClick={NOTHING} small />
      </header>
      <span aria-hidden='true' className='atlas-rule h-0.5' />
      <div className='grid gap-4 px-5 pb-5 pt-5'>
        <Stamp s={s} className='w-40 justify-self-center' />
        <p className='text-center text-sm'>{s.text}</p>
        <LandmarkTally s={s} centred />
        <Buttons />
      </div>
    </div>
  );
}

// 4. The stamp on a stub down the left, the words beside it, the rest under a tear line
function StubTicket({ s, titleId }) {
  return (
    <div className={`${TICKET} ${INNER_LINE} grid-cols-[8rem_minmax(0,1fr)]`}>
      <div className='grid place-items-center px-3 py-5'>
        <Stamp s={s} className='w-full' />
      </div>
      <div className='relative grid content-start gap-2 border-l border-dashed border-atlas-gold-muted px-4 pb-4 pt-4'>
        <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
          <p className={`${LABEL} pt-1.5`}>Your passport</p>
          <CloseStamp label='Close' onClick={NOTHING} small />
        </div>
        {s.kicker ? <p className='text-sm font-semibold uppercase tracking-wider text-atlas-gold-muted'>{s.kicker}</p> : null}
        <h3 id={titleId} className='text-xl font-bold leading-tight text-atlas-title'>
          {s.title}
        </h3>
        <p className='text-sm'>{s.text}</p>
      </div>
      <div className='relative col-span-2 grid gap-4 border-t border-dashed border-atlas-gold-muted px-5 pb-5 pt-4'>
        <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5`} />
        <LandmarkTally s={s} />
        <Buttons />
      </div>
    </div>
  );
}

// 5. What next: the words as steps, done ones ticked
function StepsTicket({ s, titleId }) {
  return (
    <div className={TICKET}>
      <div className='grid gap-4 px-5 pb-5 pt-4'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3'>
          <div className='grid gap-1'>
            {s.kicker ? <p className='text-sm font-semibold uppercase tracking-wider text-atlas-gold-muted'>{s.kicker}</p> : null}
            <h3 id={titleId} className='text-2xl font-bold leading-tight text-atlas-title'>
              {s.title}
            </h3>
          </div>
          <CloseStamp label='Close' onClick={NOTHING} small />
        </div>
        <div className='grid grid-cols-[7rem_minmax(0,1fr)] items-center gap-4'>
          <Stamp s={s} />
          <p className='text-sm'>{s.short}</p>
        </div>
        <div className='grid gap-2'>
          <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 text-xs font-bold uppercase tracking-xl text-atlas-gold'>
            What next
            <span aria-hidden='true' className='h-px bg-atlas-gold-muted' />
          </p>
          <ul className='grid gap-2 text-sm'>
            {s.done.map((step) => (
              <li key={step} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3'>
                <span aria-hidden='true' className='grid size-5 place-items-center rounded-full bg-atlas-gold text-2xs text-atlas-deep'>
                  <FaCheck />
                </span>
                <span>{step}</span>
              </li>
            ))}
            {s.next.map((step) => (
              <li key={step} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3'>
                <span aria-hidden='true' className='size-5 rounded-full border-2 border-dashed border-atlas-gold-muted' />
                <span>{step}</span>
              </li>
            ))}
          </ul>
        </div>
        <Buttons />
      </div>
    </div>
  );
}

// 6. The back of a postcard home, on cream: the passport stamp its postage stamp, postmarked
function PostcardTicket({ s, titleId, kind }) {
  return (
    <div className={CREAM}>
      <div className='grid gap-4 px-5 pb-5 pt-4'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
          <p className='text-2xs font-semibold uppercase tracking-xl text-(--cream-gold)'>Post card · Par avion</p>
          <CloseStamp label='Close' onClick={NOTHING} small />
        </div>
        <div className='grid grid-cols-[minmax(0,1fr)_7.5rem] items-start gap-4'>
          <div className='grid content-start gap-2'>
            <p className='text-sm italic text-(--cream-gold)'>{s.greeting}</p>
            <h3 id={titleId} className='text-2xl font-bold italic leading-tight'>
              {kind === 'country' ? `${s.place}!` : s.title}
            </h3>
            <p className='text-sm italic'>{s.text}</p>
          </div>
          {/* The postage stamp: the passport's stamp on a white stamp with a dashed (perforated)
              edge, a red postmark landing over its corner */}
          <div aria-hidden='true' className='relative grid'>
            <div className='grid rotate-2 border-2 border-dashed border-(--cream-edge) bg-photo-white p-1.5 shadow-paper'>
              <Stamp s={s} paper />
            </div>
            <Postmark id={`lab-celebration-postmark-${kind}`} top='Arrived' bottom='22 Dec 2026' middle='plane' className='postmark-red absolute -bottom-9 right-0 w-16 -rotate-12' />
          </div>
        </div>
        <dl className='grid gap-1 pt-2 text-sm'>
          <div className='grid grid-cols-[4.5rem_minmax(0,1fr)] border-b border-dashed border-(--cream-edge) pb-1'>
            <dt className='italic text-(--cream-gold)'>To</dt>
            <dd className='font-semibold'>My passport</dd>
          </div>
          <div className='grid grid-cols-[4.5rem_minmax(0,1fr)] border-b border-dashed border-(--cream-edge) pb-1'>
            <dt className='italic text-(--cream-gold)'>Page</dt>
            <dd className='font-semibold'>{s.place}</dd>
          </div>
          <div className='grid grid-cols-[4.5rem_minmax(0,1fr)] border-b border-dashed border-(--cream-edge) pb-1'>
            <dt className='italic text-(--cream-gold)'>Next</dt>
            <dd className='font-semibold'>{s.progress}</dd>
          </div>
        </dl>
        <Buttons />
      </div>
    </div>
  );
}

// The passport page's fine engraved pattern (as a visa page's), in the cream's own gold
const ENGRAVED = {
  backgroundImage:
    'repeating-radial-gradient(circle at 50% 115%, color-mix(in srgb, var(--cream-gold) 14%, transparent) 0 1px, transparent 1px 7px), repeating-radial-gradient(circle at 50% -15%, color-mix(in srgb, var(--cream-gold) 9%, transparent) 0 1px, transparent 1px 9px)',
};

// The engraved waves along a passport page's foot
function Waves() {
  return (
    <svg aria-hidden='true' viewBox='0 0 240 24' preserveAspectRatio='none' className='h-6 w-full text-(--cream-gold) opacity-50'>
      {[4, 9, 14, 19].map((y) => (
        <path key={y} d={`M0 ${y} Q 15 ${y - 4} 30 ${y} T 60 ${y} T 90 ${y} T 120 ${y} T 150 ${y} T 180 ${y} T 210 ${y} T 240 ${y}`} fill='none' stroke='currentColor' strokeWidth='0.8' />
      ))}
    </svg>
  );
}

// 7. A passport's visa page on cream: the stamp large in the middle
function PageTicket({ s, titleId }) {
  return (
    <div className={CREAM} style={ENGRAVED}>
      <div className='grid gap-4 px-5 pb-5 pt-4'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-3 border-b border-(--cream-edge) pb-2'>
          <p className='text-2xs font-semibold uppercase tracking-xl text-(--cream-gold)'>Visas · Entries</p>
          <p className='font-mono text-sm font-bold tracking-widest text-(--cream-gold)'>{s.code}</p>
          <CloseStamp label='Close' onClick={NOTHING} small />
        </div>
        <Stamp s={s} paper className='w-44 -rotate-6 justify-self-center' />
        <div className='grid gap-1 text-center'>
          {s.kicker ? <p className='text-sm font-semibold uppercase tracking-wider text-(--cream-gold)'>{s.kicker}</p> : null}
          <h3 id={titleId} className='text-2xl font-bold leading-tight'>
            {s.title}
          </h3>
          <p className='text-sm'>{s.text}</p>
          <p className='pt-1 text-sm font-medium'>{s.progress}</p>
        </div>
        <Waves />
        <Buttons />
      </div>
    </div>
  );
}

// One row of the arrivals board: a tile per letter, padded to its width, flapping in
function Flaps({ text, width, className = '', delay = 0 }) {
  const letters = text.toUpperCase().padEnd(width, ' ').split('');
  return (
    <span className={`grid grid-flow-col justify-start gap-0.5 ${className}`}>
      {letters.map((letter, i) => (
        <span
          // The tiles are places on the board, so their place is their key
          key={i}
          className='flap-tile grid h-6 w-4 place-items-center text-xs motion-safe:animate-flap-in'
          style={{ '--flap-delay': `${delay + i * 60}ms` }}
        >
          {letter === ' ' ? ' ' : letter}
        </span>
      ))}
    </span>
  );
}

// 8. An arrivals board across the top, the place flapping in
function BoardTicket({ s, titleId }) {
  return (
    <div className={TICKET}>
      <div className='grid gap-4 px-5 pb-5 pt-4'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3'>
          <div aria-hidden='true' className='grid w-fit max-w-full gap-2 rounded-lg border border-atlas-gold-muted bg-atlas-deep p-3 font-mono'>
            <p className='grid grid-cols-[auto_1fr] items-center gap-2 text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
              <LoadingVehicle kind='plane' className='h-3 w-7 text-atlas-gold' />
              Arrivals
            </p>
            <span className='grid grid-flow-col justify-start gap-3 text-atlas-cream'>
              <Flaps text={s.board.place} width={9} />
            </span>
            <Flaps text={s.board.status} width={9} delay={600} className='text-atlas-gold-bright' />
          </div>
          <CloseStamp label='Close' onClick={NOTHING} small />
        </div>
        <div className='grid grid-cols-[minmax(0,1fr)_7rem] items-center gap-4'>
          <div className='grid content-start gap-2'>
            {s.kicker ? <p className='text-sm font-semibold uppercase tracking-wider text-atlas-gold-muted'>{s.kicker}</p> : null}
            <h3 id={titleId} className='text-2xl font-bold leading-tight text-atlas-title'>
              {s.title}
            </h3>
            <p className='text-sm'>{s.text}</p>
          </div>
          <Stamp s={s} />
        </div>
        <p className='text-sm font-medium'>{s.progress}</p>
        <Buttons />
      </div>
    </div>
  );
}

const DESIGNS = {
  now: NowTicket,
  pass: PassTicket,
  strip: StripTicket,
  stub: StubTicket,
  steps: StepsTicket,
  postcard: PostcardTicket,
  page: PageTicket,
  board: BoardTicket,
};

/**
 * Dev only (the design lab): the celebration's ticket in one design (utils/designLab/
 * celebrationOptions.js), drawn for `kind`, 'country' (Greenland marked visited, as the user's
 * picture) or 'landmark' (the Eiffel Tower ticked), at the ticket's width on the map (24rem). Its
 * buttons and close stamp do nothing here.
 */
function CelebrationTicketSample({ design, kind }) {
  const Ticket = DESIGNS[design] || NowTicket;
  const s = SAMPLES[kind] || SAMPLES.country;
  const titleId = `lab-celebration-${design}-${kind}`;
  return (
    <section aria-labelledby={titleId} className='grid w-full max-w-sm' data-lab-celebration-ticket={kind}>
      <Ticket s={s} titleId={titleId} kind={kind} />
    </section>
  );
}

export default CelebrationTicketSample;
