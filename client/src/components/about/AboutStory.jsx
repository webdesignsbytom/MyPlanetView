import React from 'react';
// Data
import { aboutStory } from '@/utils/data/aboutData';
// Components
import AboutColumns from './AboutColumns';

// Why the site exists, on the paper beside its heading
function AboutStory() {
  return (
    <AboutColumns id='about-story' kicker={aboutStory.kicker} title={aboutStory.title} data-about-story=''>
      {aboutStory.paragraphs.map((paragraph) => (
        <p key={paragraph} className='max-w-prose'>
          {paragraph}
        </p>
      ))}
    </AboutColumns>
  );
}

export default AboutStory;
