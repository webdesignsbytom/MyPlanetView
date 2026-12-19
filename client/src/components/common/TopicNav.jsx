import React from 'react';
// Data
import { CHEVRON_RIGHT_ICON, COMPASS_ICON } from '@/utils/data/svgIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';

/**
 * The parts of a card of topics, the FAQ's "Browse topics" (17 Dec 2026, the user's design) and
 * the account page's index (19 Dec 2026, the user's wish: "make the account page selector the
 * style of this one from faq page"). The card is `faq-card`, each topic a `faq-topic` pill: a
 * cream pill with navy words, the one showing burgundy with a gold edge (styles/faq.css, which the
 * page imports; the pill's classes are utils/layout/topicPills.js). No react-icons here: the FAQ
 * page is eager.
 */

/** The card's heading: a compass between two gold lines over its words in spaced capitals. */
export function TopicsHeading({ id, children }) {
  return (
    <header className='grid justify-items-center gap-3'>
      <span aria-hidden='true' className='grid w-full grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3 px-6'>
        <span className='h-px bg-atlas-gold-muted' />
        <SvgIcon icon={COMPASS_ICON} className='size-7 text-atlas-gold' />
        <span className='h-px bg-atlas-gold-muted' />
      </span>
      <h2 id={id} className='text-sm font-semibold uppercase tracking-xl sm:text-base'>
        {children}
      </h2>
    </header>
  );
}

const RING = {
  usual: 'size-9 [&_svg]:size-4.5',
  small: 'size-7 [&_svg]:size-3.5',
};

/** Inside a topic pill: its icon in a ring, its name and an arrow. */
export function TopicPillParts({ icon, size = 'usual', children }) {
  return (
    <>
      <span aria-hidden='true' className={`faq-topic-icon grid place-items-center rounded-full ${RING[size]}`}>
        {icon}
      </span>
      <span>{children}</span>
      <SvgIcon icon={CHEVRON_RIGHT_ICON} className={size === 'small' ? 'size-2.5' : 'size-3'} />
    </>
  );
}
