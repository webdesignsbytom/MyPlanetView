import React from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
import { FiCamera, FiMap, FiShare2, FiUserPlus } from 'react-icons/fi';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';
import StepMark from './StepMark';
// Data
import { aboutSteps } from '@/utils/data/aboutData';

const STEP_ICONS = {
  start: FiUserPlus,
  colour: FiMap,
  photos: FiCamera,
  share: FiShare2,
};

// Each stamp's tilt, as a rubber stamp pressed by hand
const TILTS = ['-rotate-6', 'rotate-3', '-rotate-3', 'rotate-6'];

const twoDigits = (number) => String(number).padStart(2, '0');
const NUMBER_WORDS = ['One', 'Two', 'Three', 'Four', 'Five', 'Six'];

/**
 * How it works (#how-it-works). 17 Dec 2026, in the user's design's "Our journey" timeline;
 * 19 Dec 2026, the user's wish ("needs a bit of a style boost its ugly"): a journey of four
 * stops on the navy card, the heading over its gold swash with a kicker above. Each step is a
 * rubber stamp (its icon in a double gold ring, tilted, its number on a burgundy disc), then a
 * stub card with "Step 01", its title and its line. The stamps are joined by a dashed flight path
 * with a plane between each two: across from xl (narrower, four columns broke the titles word by
 * word), and below it down the stamps' side, each step a row. The design's dates and member counts were made up, so the steps of starting a map
 * take their place.
 */
function AboutSteps() {
  const { items } = aboutSteps;
  return (
    <section
      id='how-it-works'
      aria-labelledby='about-steps-title'
      className='about-card grid scroll-mt-6 gap-10 px-5 py-10 sm:px-12 sm:py-12'
      data-about-steps=''
    >
      <header className='ground-inset grid justify-items-center gap-3 text-center'>
        <LinedKicker size='small' className='text-atlas-gold'>
          {`${NUMBER_WORDS[items.length - 1] || items.length} steps to your map`}
        </LinedKicker>
        <h2 id='about-steps-title' className='text-3xl font-bold uppercase tracking-wide sm:text-4xl'>
          {aboutSteps.title}
        </h2>
        <GoldSwash className='w-40 text-atlas-gold' />
      </header>

      <ol className='grid gap-8 xl:grid-cols-4 xl:gap-x-0'>
        {items.map(({ id, title, text }, index) => {
          const Icon = STEP_ICONS[id];
          const last = index === items.length - 1;
          return (
            <li
              key={id}
              data-about-step={id}
              className='relative grid grid-cols-[5rem_minmax(0,1fr)] items-start gap-4 xl:grid-cols-1 xl:grid-rows-[auto_1fr] xl:justify-items-center xl:gap-5 xl:px-3'
            >
              {/* The flight path to the next stop, its plane half way: down the side below xl,
                  across from xl (from this stamp's edge to the next one's) */}
              {/* Out of the flow (absolute), so they take no cell of the step's grid */}
              {last ? null : (
                <>
                  <span aria-hidden='true' data-about-step-path='' className='about-step-path absolute -bottom-6 left-10 top-24 border-l-2 xl:hidden' />
                  <span aria-hidden='true' data-about-step-path='' className='about-step-path absolute left-[calc(50%+3.25rem)] right-[calc(-50%+3.25rem)] top-10 hidden border-t-2 xl:block' />
                  <FaPlane aria-hidden='true' className='absolute left-full top-10 hidden -translate-x-1/2 -translate-y-1/2 text-lg text-atlas-gold xl:block' />
                </>
              )}

              <span aria-hidden='true' className={`about-step-stamp relative grid size-20 place-items-center rounded-full text-3xl ${TILTS[index % TILTS.length]}`} data-about-step-stamp=''>
                {Icon ? <Icon /> : null}
                <span className='about-step-number absolute -right-1 -top-1 grid size-7 place-items-center rounded-full text-xs font-bold'>{index + 1}</span>
              </span>

              {/* A ticket (styles/about.css): "Step 01" and the step's own mark (StepMark; 20 Dec
                  2026, the user's wish: no barcodes), a perforation punched at both ends, then
                  the step */}
              <div className='about-step-card grid h-full grid-rows-[auto_auto_1fr] overflow-hidden rounded-xl xl:w-full xl:text-center' data-about-step-card=''>
                <span aria-hidden='true' className='grid grid-cols-[auto_auto] items-center justify-between gap-3 px-5 pb-3 pt-4'>
                  <span className='grid grid-flow-col items-baseline gap-2'>
                    <span className='text-2xs font-semibold uppercase tracking-xl text-atlas-gold-muted'>Step</span>{' '}
                    <span className='text-2xl font-bold leading-none text-atlas-gold'>{twoDigits(index + 1)}</span>
                  </span>
                  <StepMark step={id} className='h-6 w-12' />
                </span>
                <span aria-hidden='true' className='about-step-perforation relative border-t-2 border-dashed' data-about-step-perforation=''>
                  <span className='about-step-notch absolute -left-2.5 -top-2.5 size-5 rounded-full' />
                  <span className='about-step-notch absolute -right-2.5 -top-2.5 size-5 rounded-full' />
                </span>
                <div className='grid content-start gap-2 px-5 pb-5 pt-3'>
                  <h3 className='text-xl font-bold leading-snug'>{title}</h3>
                  <p className='italic leading-relaxed'>{text}</p>
                </div>
              </div>
            </li>
          );
        })}
      </ol>
    </section>
  );
}

export default AboutSteps;
