import React from 'react';
// Icons
import { FiCoffee, FiLock, FiMapPin, FiUsers } from 'react-icons/fi';

// Each section's icon, in a gold ring beside its heading (8 Dec 2026, the user's wish)
const SECTION_ICONS = {
  'about-story': FiMapPin,
  'about-made-for': FiUsers,
  'about-privacy': FiLock,
  'about-who': FiCoffee,
};

// One titled block of About page copy, on the story card (split by dashed perforations):
// stacked below lg, the heading beside its paragraphs from lg up
function AboutSection({ id, title, paragraphs }) {
  const Icon = SECTION_ICONS[id];
  return (
    <section className='grid gap-y-3 py-6 first:pt-0 last:pb-0 lg:grid-cols-[minmax(0,16rem)_minmax(0,1fr)] lg:gap-x-12 xl:grid-cols-[minmax(0,20rem)_minmax(0,1fr)]' aria-labelledby={id}>
      <h2
        id={id}
        className={`font-travel text-2xl uppercase tracking-wide text-colour6 sm:text-3xl ${
          Icon ? 'grid grid-cols-[auto_minmax(0,1fr)] content-start items-center gap-x-3' : ''
        }`}
      >
        {Icon ? (
          <span aria-hidden='true' data-section-icon='' className='grid size-10 place-items-center rounded-full border border-colour6 text-xl sm:size-12 sm:text-2xl'>
            <Icon />
          </span>
        ) : null}
        <span>{title}</span>
      </h2>
      <div className='grid gap-y-3'>
        {paragraphs.map((paragraph) => (
          <p key={paragraph} className='max-w-prose leading-relaxed'>
            {paragraph}
          </p>
        ))}
      </div>
    </section>
  );
}

export default AboutSection;
