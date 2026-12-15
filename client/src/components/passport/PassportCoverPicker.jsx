import React from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';
// Utils
import { COVER_COLOURS, COVER_LETTERINGS, planCoverColour, planLettering } from '@/utils/passport/passportBook';

const SWATCH = 'grid h-12 w-12 place-items-center rounded-full border-4 shadow-paper peer-[:focus-visible:not([data-pointer-focus])]:ring-4 peer-[:focus-visible:not([data-pointer-focus])]:ring-colour6';
const CHOICE = 'relative grid cursor-pointer justify-items-center gap-1 text-center text-sm';
const LEGEND = 'font-travel text-lg uppercase tracking-wide text-colour9';

function PlanNote({ shown }) {
  return shown ? <span className='block text-2xs opacity-80'>Your plan’s</span> : null;
}

/**
 * The passport cover's colour (26 Nov 2026, the user's wish: "just the cover colour") and its
 * lettering, gold or silver (27 Nov 2026, the user's wish: "we need an option for silver or gold
 * lettering"), for the map's owner and co-owners: a round swatch of leather per colour, then one
 * per lettering, drawn on the cover's leather; the ones in use ticked. `value` is the colour
 * chosen and `lettering` the lettering (null: the plan's own, `plan`'s); `onChange` and
 * `onLetteringChange` get the new one (the plan's own goes back to null, so it follows the plan).
 * `busy` while it's saved; `error` says why it wasn't.
 */
function PassportCoverPicker({ value, lettering = null, plan, onChange, onLetteringChange, busy = false, error = '' }) {
  const planColour = planCoverColour(plan);
  const current = value || planColour;
  const board = COVER_COLOURS.find((colour) => colour.id === current);
  const planFoil = planLettering(plan);
  const currentFoil = lettering || planFoil;
  return (
    <div className='grid gap-5' aria-busy={busy ? 'true' : undefined}>
      <fieldset className='grid gap-3'>
        <legend className={LEGEND}>Cover colour</legend>
        <div className='grid grid-cols-3 gap-3 sm:grid-cols-6'>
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
                <span
                  aria-hidden='true'
                  className={`${SWATCH} text-poster-cream ${on ? 'border-poster-red' : 'border-poster-brown/40'}`}
                  style={{ backgroundColor: `var(${colour.token})` }}
                >
                  {on ? <FaCheck /> : null}
                </span>
                <span>
                  {colour.label}
                  <PlanNote shown={colour.id === planColour} />
                </span>
              </label>
            );
          })}
        </div>
      </fieldset>
      <fieldset className='grid gap-3'>
        <legend className={LEGEND}>Lettering</legend>
        <div className='grid grid-cols-3 gap-3 sm:grid-cols-6'>
          {COVER_LETTERINGS.map((foil) => {
            const on = foil.id === currentFoil;
            return (
              <label key={foil.id} className={CHOICE} data-cover-lettering={foil.id}>
                <input
                  type='radio'
                  name='passport-cover-lettering'
                  value={foil.id}
                  checked={on}
                  disabled={busy}
                  onChange={() => onLetteringChange(foil.id === planFoil ? null : foil.id)}
                  className='peer sr-only'
                />
                {/* The letters in that foil on the cover's own leather */}
                <span
                  aria-hidden='true'
                  className={`${SWATCH} relative font-passport text-lg font-semibold ${on ? 'border-poster-red' : 'border-poster-brown/40'}`}
                  style={{ backgroundColor: `var(${board.token})`, color: `var(--foil-${foil.token})` }}
                >
                  Aa
                  {on ? (
                    <span className='absolute -bottom-1 -right-1 grid h-5 w-5 place-items-center rounded-full bg-poster-red text-2xs text-poster-cream'>
                      <FaCheck />
                    </span>
                  ) : null}
                </span>
                <span>
                  {foil.label}
                  <PlanNote shown={foil.id === planFoil} />
                </span>
              </label>
            );
          })}
        </div>
      </fieldset>
      <p className='text-xs'>Everyone who opens the passport sees the colour and lettering chosen.</p>
      {error ? (
        <p role='alert' className='text-sm font-medium text-status-critical'>
          {error}
        </p>
      ) : null}
    </div>
  );
}

export default PassportCoverPicker;
