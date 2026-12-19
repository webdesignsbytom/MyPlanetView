import React from 'react';
// Icons
import { FiCalendar, FiFlag, FiInfo, FiMap, FiMusic, FiUsers } from 'react-icons/fi';
// Data
import { guideContents } from '@/utils/countries/countriesIndexWords';
// Components
import LinedKicker from '@/components/common/LinedKicker';
import StubTicket from '@/components/common/StubTicket';

const ICONS = { when: FiCalendar, festivals: FiMusic, culture: FiUsers, landmarks: FiFlag, facts: FiInfo, map: FiMap };

/**
 * "What a guide tells you" on the guides' index (19 Dec 2026, the user's wish: "probably needs
 * some more text info to help with seo"; a list page earns its place with words of its own, the
 * SEO playbook's C10): its heading and a line on the page's ground, then a ticket for each part a
 * guide has, in a guide's order (common/StubTicket, as About's "What you can keep"), two to a row
 * from lg.
 */
function CountriesGuideContents() {
  return (
    <section aria-labelledby='countries-contents-title' className='grid gap-8' data-countries-contents=''>
      <header className='ground-inset grid justify-items-center gap-3 text-center text-ground-ink'>
        <LinedKicker size='small'>{guideContents.kicker}</LinedKicker>
        <h2 id='countries-contents-title' className='max-w-3xl text-3xl font-bold uppercase leading-tight tracking-wide text-ground-title sm:text-4xl'>
          {guideContents.title}
        </h2>
        <p className='max-w-2xl text-lg leading-relaxed text-ground-muted'>{guideContents.intro}</p>
      </header>
      <ul className='grid gap-3 lg:grid-cols-2'>
        {guideContents.items.map(({ id, title, text }, index) => (
          <StubTicket key={id} icon={ICONS[id]} number={index + 1} data-countries-content-item={id}>
            <h3 className='text-xl font-bold leading-snug sm:text-2xl'>{title}</h3>
            <p className='leading-relaxed'>{text}</p>
          </StubTicket>
        ))}
      </ul>
    </section>
  );
}

export default CountriesGuideContents;
