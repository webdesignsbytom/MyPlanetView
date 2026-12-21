import React from 'react';
// Icons
import { FaArrowLeft, FaArrowRight } from 'react-icons/fa';
// Data
import { BUTTON_COLOURS } from '@/utils/buttonColourLab/buttonColours';
// Components
import Button from '@/components/common/Button';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';

const OPTIONS = BUTTON_COLOURS.map((option, i) => ({ value: option.id, label: `${i + 1}. ${option.name}` }));

/**
 * Dev server only: the button colour lab's switcher (21 Dec 2026), stuck to the top of the screen
 * as the page scrolls, navy in both modes: the colour shown (`colour`) in the site's dropdown, the
 * one before and after it (`onStep(-1)`, `onStep(1)`; the arrow keys too, ButtonColourLabPage),
 * and what it is.
 */
function ColourSwitcher({ colour, onChoose, onStep }) {
  const number = BUTTON_COLOURS.findIndex((option) => option.id === colour.id) + 1;
  return (
    <div data-keep-navy='' className='atlas-card atlas-fields sticky top-3 z-30 grid gap-3 px-5 py-4 sm:px-6' aria-label='Button colour' role='group'>
      <div className='grid items-center gap-3 sm:grid-cols-[auto_minmax(0,20rem)_auto_minmax(0,1fr)]'>
        <Button quiet small onClick={() => onStep(-1)} ariaLabel='The colour before'>
          <FaArrowLeft aria-hidden='true' className='self-center' />
          <span>Previous</span>
        </Button>
        <PlainOptionSelect id='lab-button-colour' value={colour.id} onChange={(e) => onChoose(e.target.value)} options={OPTIONS} ariaLabel='Button colour' />
        <Button quiet small onClick={() => onStep(1)} ariaLabel='The colour after'>
          <span>Next</span>
          <FaArrowRight aria-hidden='true' className='self-center' />
        </Button>
        <p className='text-sm' aria-live='polite'>
          <span className='font-bold text-atlas-gold'>
            {number} of {BUTTON_COLOURS.length}:
          </span>{' '}
          {colour.about}
        </p>
      </div>
    </div>
  );
}

export default ColourSwitcher;
