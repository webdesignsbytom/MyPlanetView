import React from 'react';
// Utils
import { VISITED_FINISHES } from '@/utils/map/mapDesign';
import { SETTINGS_SUBHEADING } from '@/components/map/settings/settingsLook';

/**
 * A metallic finish for the places been to, beside their colour (25 Nov 2026, the user's wish:
 * "a few options next to the colour selector for visited country, like gold silver bronze"):
 * "Metallic finish", then a button per metal, a piece of the metal's own picture and its name
 * (18 Dec 2026, the user's design), the one shown pressed and ringed in gold. `value` is the
 * map's `visitedFinish`; `onChange(id)` chooses one, and pressing the chosen one again goes
 * back to the plain colour (`onChange(null)`), as choosing a colour does.
 *
 * Nothing moves when one is chosen, and nothing runs out of its box (19 Dec 2026, the user's
 * reports: Gold's ring ran past the part's edge and was cut off, the row shifted for it, and on a
 * wide screen "Bronze" ran past the edge and gave the part a sideways scrollbar): the name sits
 * over the metals; each metal has a column of its own, at least as wide as its button with its
 * name in bold, the columns dropping to a second line where the row is too narrow for three
 * (`data-finish-row`); and each swatch sits in a frame as big as it is with its ring, the ring
 * drawn inside it (`data-finish-frame`), so a chosen one needs no room it hadn't already.
 */
function VisitedFinishPicker({ id, value = null, onChange }) {
  return (
    <div className='grid min-w-0 gap-2' data-visited-finish-picker>
      <span id={`${id}-label`} className={SETTINGS_SUBHEADING}>
        Metallic finish
      </span>
      <div role='group' aria-labelledby={`${id}-label`} className='grid grid-cols-[repeat(auto-fill,minmax(6.25rem,1fr))] gap-2' data-finish-row=''>
        {VISITED_FINISHES.map((finish) => {
          const on = value === finish.id;
          return (
            <button
              key={finish.id}
              type='button'
              aria-pressed={on}
              onClick={() => onChange(on ? null : finish.id)}
              data-finish={finish.id}
              className='group grid cursor-pointer grid-cols-[auto_auto] items-center justify-self-start gap-1.5 text-left text-base text-atlas-cream'
            >
              <span
                aria-hidden='true'
                className={`grid h-10 w-10 place-items-center rounded-lg border-2 transition ${on ? 'border-atlas-gold-bright' : 'border-transparent'}`}
                data-finish-frame=''
              >
                <span
                  aria-hidden='true'
                  className={`h-8 w-8 rounded-md border bg-cover bg-center transition ${
                    on ? 'border-atlas-gold-bright' : 'border-poster-brown/60 group-hover:border-atlas-gold'
                  }`}
                  style={{ backgroundImage: `url("${finish.texture}")` }}
                  data-finish-swatch
                />
              </span>
              {/* Its name, as wide as it is in bold whether chosen or not */}
              <span className='grid' data-finish-name=''>
                <span aria-hidden='true' className='invisible col-start-1 row-start-1 font-semibold'>
                  {finish.label}
                </span>
                <span className={`col-start-1 row-start-1 ${on ? 'font-semibold text-atlas-gold-bright' : ''}`}>{finish.label}</span>
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default VisitedFinishPicker;
