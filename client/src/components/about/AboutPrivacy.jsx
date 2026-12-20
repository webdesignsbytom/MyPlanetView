import React from 'react';
// Icons
import { FiCheck } from 'react-icons/fi';
// Constants
import { FAQ_PAGE_URL, LEGAL_AGREEMENTS_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutPrivacy } from '@/utils/data/aboutData';
// Components
import AppLink from '@/components/common/AppLink';
import AboutColumns from './AboutColumns';
import PrivateStamp from './PrivateStamp';

/**
 * The privacy promise (17 Dec 2026, in the user's design: "Your data", "Private until you share
 * it" beside a list of gold ticks): its words, the promises, then the FAQ's privacy questions and
 * the privacy policy. Under its heading on the left from lg (after its words before), its "Private"
 * stamp, as the story has the passport office's (20 Dec 2026, the user's wish).
 */
function AboutPrivacy() {
  return (
    <AboutColumns
      id='about-privacy'
      kicker={aboutPrivacy.kicker}
      title={aboutPrivacy.title}
      aside={<PrivateStamp className='max-w-36 justify-self-center lg:ml-6 lg:max-w-48 lg:justify-self-start' />}
      data-about-privacy=''
    >
      <p className='max-w-prose'>{aboutPrivacy.intro}</p>
      <ul className='grid gap-3'>
        {aboutPrivacy.points.map((point) => (
          <li key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-x-3'>
            <FiCheck aria-hidden='true' className='about-tick translate-y-1 text-xl' strokeWidth={3} />
            <span>{point}</span>
          </li>
        ))}
      </ul>
      <ul className='grid gap-2 sm:grid-flow-col sm:justify-start sm:gap-8' data-about-privacy-links=''>
        <li>
          <AppLink to={`${FAQ_PAGE_URL}#faq-privacy`} label='Questions about privacy and sharing' />
        </li>
        <li>
          <AppLink to={`${LEGAL_AGREEMENTS_PAGE_URL}#privacy-policy`} label='Read the privacy policy' />
        </li>
      </ul>
    </AboutColumns>
  );
}

export default AboutPrivacy;
