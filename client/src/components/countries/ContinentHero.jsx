import React from 'react';
// Utils
import { continentHero } from '@/utils/countries/countriesIndexWords';
// Components
import PageHero from '@/components/common/PageHero';
import ContinentShape from './ContinentShape';

/**
 * A continent's page's top (/travel/europe; 26 Dec 2026, the user's pick): /travel's (PageHero),
 * the continent's name as its h1 (`name`; 'wide', so NORTH AMERICA fits a phone), a line and its
 * intro (#continent-subtitle, the page's description), then, where /travel has its photos, the
 * continent's shape drawn large in gold from the site's own map: no photo to find, nothing to
 * download. As tall as a wide screen allows, narrower on a phone, centred in its box.
 */
function ContinentHero({ continent, name, count }) {
  const words = continentHero(name, count);
  return (
    <PageHero
      name='continent'
      headingId='continent-title'
      kicker={words.kicker}
      title={name}
      titleSize='wide'
      tagline={words.tagline}
      intro={words.intro}
      introId='continent-subtitle'
      art={<ContinentShape continent={continent} className='block h-[min(22rem,70vw)] w-full max-w-4xl text-ground-gold' data-continent-hero-shape='' />}
    />
  );
}

export default ContinentHero;
