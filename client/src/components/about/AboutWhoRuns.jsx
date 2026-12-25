import React from 'react';
// Constants
import { CONTACT_PAGE_URL, COUNTRIES_PAGE_URL, GUIDE_AUTHOR_ANCHOR } from '@/utils/constants/routes';
// Data
import { aboutWhoRuns } from '@/utils/data/aboutData';
// Components
import AppLink from '@/components/common/AppLink';
import AboutColumns from './AboutColumns';

// Who runs the site (the SEO playbook's C7: who's behind it), and a way to reach them: its button in
// the middle on a phone (20 Dec 2026, the user's wish), at the words' left from sm. After the first
// paragraph, who writes the country guides (#guide-writer, each guide's byline links it; the SEO
// review of 26 Dec 2026, section 2.4), clear of the page's top when scrolled to.
function AboutWhoRuns() {
  const [first, ...rest] = aboutWhoRuns.paragraphs;
  const { guideWriter } = aboutWhoRuns;
  return (
    <AboutColumns id='about-who' kicker={aboutWhoRuns.kicker} title={aboutWhoRuns.title} data-about-who=''>
      <p className='max-w-prose'>{first}</p>
      <p id={GUIDE_AUTHOR_ANCHOR} className='max-w-prose scroll-mt-6' data-about-guide-writer=''>
        {guideWriter.before}
        <AppLink to={COUNTRIES_PAGE_URL} label={guideWriter.link} className='underline underline-offset-2 hover:opacity-80' />
        {guideWriter.after}
      </p>
      {rest.map((paragraph) => (
        <p key={paragraph} className='max-w-prose'>
          {paragraph}
        </p>
      ))}
      <AppLink to={CONTACT_PAGE_URL} label='Send us a message' className='btn-poster justify-self-center sm:justify-self-start' />
    </AboutColumns>
  );
}

export default AboutWhoRuns;
