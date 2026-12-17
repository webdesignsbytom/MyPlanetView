import React from 'react';
// Icons
import { FiCamera, FiMap, FiShare2, FiUserPlus } from 'react-icons/fi';
// Data
import { aboutSteps } from '@/utils/data/aboutData';

const STEP_ICONS = {
  start: FiUserPlus,
  colour: FiMap,
  photos: FiCamera,
  share: FiShare2,
};

/**
 * How it works (#how-it-works; 17 Dec 2026, in the user's design's "Our journey" timeline: a navy
 * card, its heading between gold lines, then each step an icon in a gold ring on one gold line,
 * its title and a line in italics; a column of steps before md). The design's dates and member
 * counts were made up, so the steps of starting a map take their place.
 */
function AboutSteps() {
  return (
    <section
      id='how-it-works'
      aria-labelledby='about-steps-title'
      className='about-card grid scroll-mt-6 gap-10 px-6 py-10 sm:px-12 sm:py-12'
      data-about-steps=''
    >
      <h2
        id='about-steps-title'
        className='grid grid-cols-[minmax(1rem,8rem)_auto_minmax(1rem,8rem)] items-center justify-center gap-4 text-center text-3xl font-bold uppercase tracking-wide sm:text-4xl'
      >
        <span aria-hidden='true' className='h-px bg-atlas-gold' />
        <span>{aboutSteps.title}</span>
        <span aria-hidden='true' className='h-px bg-atlas-gold' />
      </h2>
      <div className='relative grid'>
        {/* The line the steps stand on, from the first ring's middle to the last's */}
        <span aria-hidden='true' className='absolute inset-x-[12.5%] top-7 hidden h-px bg-atlas-gold md:block' />
        <ol className='grid gap-10 md:grid-cols-4 md:gap-6'>
          {aboutSteps.items.map(({ id, title, text }) => {
            const Icon = STEP_ICONS[id];
            return (
              <li key={id} data-about-step={id} className='relative grid content-start justify-items-center gap-3 text-center'>
                <span aria-hidden='true' className='about-ring grid size-14 place-items-center rounded-full text-2xl'>
                  {Icon ? <Icon /> : null}
                </span>
                <h3 className='text-2xl font-bold leading-snug'>{title}</h3>
                <p className='max-w-60 italic leading-relaxed'>{text}</p>
              </li>
            );
          })}
        </ol>
      </div>
    </section>
  );
}

export default AboutSteps;
