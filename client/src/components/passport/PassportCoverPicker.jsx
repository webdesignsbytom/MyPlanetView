import React, { useId } from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';
// Utils
import { COVER_COLOURS, COVER_LETTERINGS, planCoverColour, planLettering } from '@/utils/passport/passportBook';
import { PASSPORT_COVER } from '@/utils/passport/passportCards';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';
import PassportChipMark from './PassportChipMark';

// A choice: its little passport over its name, the radio hidden in it (so the card is `relative`:
// focusing a radio hidden with sr-only scrolls whatever it's placed against)
const CHOICE = 'relative grid cursor-pointer justify-items-center gap-2 text-center text-sm';

// A little closed passport: its leather, a fine foil line down the hinge, PASSPORT, a globe and
// the e-passport mark in its foil, lifted and ringed in gold when chosen, a ring for the keyboard
const BOOK =
  'relative grid h-20 w-14 content-between justify-items-center rounded-[0.2rem_0.45rem_0.45rem_0.2rem] px-1.5 pb-1.5 pt-2 font-passport shadow-[0_4px_10px_var(--atlas-shadow)] transition motion-reduce:transition-none peer-[:focus-visible:not([data-pointer-focus])]:ring-4 peer-[:focus-visible:not([data-pointer-focus])]:ring-atlas-gold-bright';
const CHOSEN = '-translate-y-1 outline-2 outline-offset-[3px] outline-atlas-gold';

// A globe in lines, as the cover's crest in small
function Globe() {
  return (
    <svg viewBox='0 0 24 24' aria-hidden='true' focusable='false' fill='none' stroke='currentColor' strokeWidth='1.3' className='size-6'>
      <circle cx='12' cy='12' r='9' />
      <ellipse cx='12' cy='12' rx='4' ry='9' />
      <path d='M3 12h18M5 7.5h14M5 16.5h14' />
    </svg>
  );
}

/** A little closed passport in `board` (a --cover-* token) with `foil` lettering (a --foil-* token). */
function LittlePassport({ board, foil, chosen }) {
  return (
    <span
      aria-hidden='true'
      className={`${BOOK} ${chosen ? CHOSEN : ''}`}
      style={{ backgroundColor: `var(${board})`, color: `var(--foil-${foil})` }}
      data-little-passport=''
    >
      <span className='absolute inset-y-1 left-1 w-px bg-current opacity-50' />
      <span className='text-[0.45rem] font-semibold uppercase leading-none tracking-wider'>Passport</span>
      <Globe />
      <PassportChipMark className='h-2.5 w-auto' />
      {chosen ? (
        <span className='absolute -right-2 -top-2 grid size-5 place-items-center rounded-full border border-atlas-gold bg-poster-red-strong text-2xs text-poster-cream'>
          <FaCheck />
        </span>
      ) : null}
    </span>
  );
}

// A group's name between gold lines, as the pass's route
function Legend({ children }) {
  return (
    <legend className='grid w-full pb-4 grid-cols-[minmax(1rem,1fr)_auto_minmax(1rem,1fr)] items-center gap-3 text-2xs uppercase tracking-xl text-atlas-gold'>
      <span aria-hidden='true' className='h-px bg-atlas-gold-muted' />
      <span>{children}</span>
      <span aria-hidden='true' className='h-px bg-atlas-gold-muted' />
    </legend>
  );
}

/**
 * The passport cover's colour (26 Nov 2026, the user's wish: "just the cover colour") and its
 * lettering, gold or silver (27 Nov 2026, the user's wish: "we need an option for silver or gold
 * lettering"; bronze too since 21 Dec 2026), for the map's owner and co-owners. Its own card in the boarding pass's look (19 Dec
 * 2026, the user's wish: "match our cool style more"): the pass's header (a kicker between gold
 * lines, "Passport design" in gold capitals, the gold swash, a line in italics), then each colour as a
 * little closed passport in that leather with the lettering in use, and each lettering as one in
 * the colour in use, the ones in use lifted, ringed and ticked. `value` is the colour chosen and
 * `lettering` the lettering (null: the plan's own, `plan`'s); `onChange` and `onLetteringChange`
 * get the new one (the plan's own goes back to null, so it follows the plan). `busy` while it's
 * saved; `error` says why it wasn't.
 */
function PassportCoverPicker({ value, lettering = null, plan, onChange, onLetteringChange, busy = false, error = '' }) {
  const headingId = useId();
  const planColour = planCoverColour(plan);
  const current = value || planColour;
  const board = COVER_COLOURS.find((colour) => colour.id === current);
  const planFoil = planLettering(plan);
  const currentFoil = lettering || planFoil;
  const foil = COVER_LETTERINGS.find((each) => each.id === currentFoil);
  return (
    <section aria-labelledby={headingId} aria-busy={busy ? 'true' : undefined} className='atlas-card grid gap-6 px-6 pb-8 pt-8 sm:px-10' data-passport-cover-card=''>
      <header className='grid justify-items-center gap-3 text-center'>
        <LinedKicker size='small' line='bg-atlas-gold' className='text-atlas-gold'>
          {PASSPORT_COVER.kicker}
        </LinedKicker>
        <h2 id={headingId} className='text-3xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] sm:text-4xl'>
          {PASSPORT_COVER.title}
        </h2>
        <GoldSwash className='h-4 w-40 text-atlas-gold sm:w-48' />
        <p className='max-w-md text-balance italic leading-snug'>{PASSPORT_COVER.subtitle}</p>
      </header>
      {/* No rule under the words: the "Cover colour" heading's own lines follow (19 Dec 2026, the
          user's wish: "we dont need two lines") */}
      <fieldset className='grid'>
        <Legend>Cover colour</Legend>
        {/* Eight colours since purple (21 Dec 2026, the user's wish): two rows of four, all in
            one row from md (at sm the eight names don't fit) */}
        <div className='grid grid-cols-4 justify-items-center gap-x-3 gap-y-6 md:grid-cols-8' data-cover-colours=''>
          {COVER_COLOURS.map((colour) => {
            const on = colour.id === current;
            return (
              <label key={colour.id} className={CHOICE} data-cover-colour={colour.id}>
                <input
                  type='radio'
                  name='passport-cover-colour'
                  value={colour.id}
                  checked={on}
                  disabled={busy}
                  onChange={() => onChange(colour.id === planColour ? null : colour.id)}
                  className='peer sr-only'
                />
                <LittlePassport board={colour.token} foil={foil?.token || 'gold'} chosen={on} />
                {/* Its name alone: no "Your plan’s" under the plan's own (19 Dec 2026, the user's
                    report: "there are no gold plans") */}
                <span>{colour.label}</span>
              </label>
            );
          })}
        </div>
      </fieldset>
      <fieldset className='grid'>
        <Legend>Lettering</Legend>
        {/* Gold, silver and bronze (21 Dec 2026, the user's wish), one row on every screen */}
        <div className='grid grid-cols-3 justify-items-center gap-3 justify-self-center sm:w-96' data-cover-letterings=''>
          {COVER_LETTERINGS.map((each) => {
            const on = each.id === currentFoil;
            return (
              <label key={each.id} className={CHOICE} data-cover-lettering={each.id}>
                <input
                  type='radio'
                  name='passport-cover-lettering'
                  value={each.id}
                  checked={on}
                  disabled={busy}
                  onChange={() => onLetteringChange(each.id === planFoil ? null : each.id)}
                  className='peer sr-only'
                />
                {/* Its foil on the cover's own leather */}
                <LittlePassport board={board.token} foil={each.token} chosen={on} />
                <span>{each.label}</span>
              </label>
            );
          })}
        </div>
      </fieldset>
      {error ? (
        <p role='alert' className='text-center text-sm font-medium text-status-critical'>
          {error}
        </p>
      ) : null}
    </section>
  );
}

export default PassportCoverPicker;
