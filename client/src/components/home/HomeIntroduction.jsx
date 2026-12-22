import React from 'react';
// Data
import { homeIntroduction } from '@/utils/data/homeData';
// Components
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
import HomeHeading from './HomeHeading';

/**
 * What the site is, first under the hero (21 Dec 2026, the user's message: a travel photo album for
 * everyone, organised on your own world map, shared privately): drawn on the page as About's parts
 * are (components/about/AboutColumns.jsx), the heading on the left, a fine gold line down the
 * middle and the words on the right from lg. Under the heading, the contact page's passport office
 * stamp in the ground's gold, as About's story has it (the same day, the user's wish); before lg
 * after the words.
 */
function HomeIntroduction() {
  return (
    <section
      aria-labelledby='home-introduction-heading'
      data-home-introduction=''
      className='ground-inset grid gap-6 lg:grid-cols-[minmax(0,0.8fr)_1px_minmax(0,1.2fr)] lg:grid-rows-[auto_minmax(0,1fr)] lg:gap-x-12'
    >
      <HomeHeading id='home-introduction-heading' kicker={homeIntroduction.kicker} title={homeIntroduction.title} />
      <span aria-hidden='true' className='hidden bg-ground-gold lg:row-span-2 lg:block' />
      <div className='grid content-start gap-4 text-lg leading-relaxed lg:row-span-2'>
        {homeIntroduction.paragraphs.map((paragraph) => (
          <p key={paragraph}>{paragraph}</p>
        ))}
      </div>
      {/* Straight under the heading: the heading's row only as tall as it, this one taking the rest */}
      <div className='grid content-start lg:col-start-1 lg:row-start-2' data-home-stamp=''>
        <PassportOfficeStamp ink='text-ground-gold' className='max-w-36 justify-self-center lg:ml-6 lg:max-w-48 lg:justify-self-start' />
      </div>
    </section>
  );
}

export default HomeIntroduction;
