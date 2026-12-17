import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { CONTACT_PAGE_URL } from '@/utils/constants/routes';
// Data
import { faqContact } from '@/utils/data/faqData';
import { ENVELOPE_ICON } from '@/utils/data/svgIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';
import CompassRose from '@/components/common/CompassRose';

/**
 * "Still have a question?" (17 Dec 2026, the user's design): a note on aged paper, tilted a little
 * on wide screens, a faint compass in its corner, and the burgundy "Contact us" button. Under the
 * topics from lg; after the questions before.
 */
function FaqContactCard({ className = '' }) {
  return (
    <section aria-labelledby='faq-contact-title' className={`faq-note relative isolate grid gap-3 overflow-hidden px-6 py-7 ${className}`} data-faq-contact=''>
      <CompassRose className='pointer-events-none absolute -bottom-12 -left-12 -z-10 size-44 text-atlas-gold-muted opacity-25' />
      <h2 id='faq-contact-title' className='text-2xl font-bold leading-tight'>
        {faqContact.title}
      </h2>
      <p className='leading-relaxed'>{faqContact.text}</p>
      <Link to={CONTACT_PAGE_URL} className='btn-poster grid grid-cols-[auto_auto] items-center gap-2 justify-self-end'>
        <SvgIcon icon={ENVELOPE_ICON} />
        <span>{faqContact.link}</span>
      </Link>
    </section>
  );
}

export default FaqContactCard;
