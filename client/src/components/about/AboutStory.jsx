import React from 'react';
// Data
import { aboutStory } from '@/utils/data/aboutData';
// Components
import AboutColumns from './AboutColumns';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';

// Why the site exists, on the paper beside its heading, with the contact page's My Planet View
// stamp under the heading on the left (20 Dec 2026, the user's wish; after the words before lg,
// where the two stack), in the ground's gold, as it's drawn straight on the page
function AboutStory() {
  return (
    <AboutColumns
      id='about-story'
      kicker={aboutStory.kicker}
      title={aboutStory.title}
      aside={<PassportOfficeStamp ink='text-ground-gold' className='max-w-36 justify-self-center lg:max-w-48 lg:justify-self-start lg:ml-6' />}
      data-about-story=''
    >
      {aboutStory.paragraphs.map((paragraph) => (
        <p key={paragraph} className='max-w-prose'>
          {paragraph}
        </p>
      ))}
    </AboutColumns>
  );
}

export default AboutStory;
