import React from 'react';
// Constants
import { CONTACT_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutWhoRuns } from '@/utils/data/aboutData';
// Components
import AppLink from '@/components/common/AppLink';
import AboutColumns from './AboutColumns';

// Who runs the site (the SEO playbook's C7: who's behind it), and a way to reach them: its button in
// the middle on a phone (20 Dec 2026, the user's wish), at the words' left from sm
function AboutWhoRuns() {
  return (
    <AboutColumns id='about-who' kicker={aboutWhoRuns.kicker} title={aboutWhoRuns.title} data-about-who=''>
      {aboutWhoRuns.paragraphs.map((paragraph) => (
        <p key={paragraph} className='max-w-prose'>
          {paragraph}
        </p>
      ))}
      <AppLink to={CONTACT_PAGE_URL} label='Send us a message' className='btn-poster justify-self-center sm:justify-self-start' />
    </AboutColumns>
  );
}

export default AboutWhoRuns;
