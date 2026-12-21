import React from 'react';
// Data
import { BUTTON_COLOURS } from '@/utils/buttonColourLab/buttonColours';

// The two grounds the buttons sit on: the navy card (light mode's cards, and the map's in both
// modes) and the cream one (dark mode's cards on the site's pages)
const GROUNDS = [
  { id: 'navy', title: 'On a navy card', look: 'atlas-tokens-navy', keepNavy: true },
  { id: 'cream', title: 'On a cream card (dark mode)', look: 'atlas-tokens-cream', keepNavy: false },
];

/**
 * Dev server only: every colour of the button colour lab side by side (21 Dec 2026), on a navy card
 * and a cream one, each a sample "Plan a trip" under its number and name. Pressing one shows it
 * on the containers below (`onChoose`); the one shown (`chosen`) is marked.
 */
function ColourSwatches({ chosen, onChoose }) {
  return (
    <div className='grid gap-6 xl:grid-cols-2'>
      {GROUNDS.map((ground) => (
        <section
          key={ground.id}
          aria-labelledby={`lab-swatches-${ground.id}`}
          data-keep-navy={ground.keepNavy ? '' : undefined}
          className={`${ground.look} atlas-card grid content-start gap-4 px-5 py-5 sm:px-6`}
        >
          <h3 id={`lab-swatches-${ground.id}`} className='text-sm font-bold uppercase tracking-wider text-atlas-gold'>
            {ground.title}
          </h3>
          <ul className='grid grid-cols-[repeat(auto-fill,minmax(11rem,1fr))] gap-2'>
            {BUTTON_COLOURS.map((option, i) => (
              <li key={option.id} className='grid'>
                <button
                  type='button'
                  aria-pressed={option.id === chosen}
                  onClick={() => onChoose(option.id)}
                  className='grid content-start justify-items-center gap-2 rounded-xl border border-transparent p-3 text-center transition-colors hover:border-atlas-gold-muted aria-pressed:border-atlas-gold aria-pressed:bg-atlas-raised'
                >
                  <span className='text-xs font-semibold leading-tight'>
                    {i + 1}. {option.name}
                  </span>
                  <span data-button-colour={option.id} aria-hidden='true' className='grid'>
                    <span className='btn-atlas [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] [--btn-size:1rem]'>Plan a trip</span>
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

export default ColourSwatches;
