import React from 'react';
import { Link } from 'react-router-dom';
// Data
import { CAMERA_ICON, CHEVRON_RIGHT_ICON, COMPASS_ICON, CREDIT_CARD_ICON, MAP_MARKED_ICON, SHIELD_ICON, USER_CIRCLE_ICON } from '@/utils/data/svgIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';

// Each group's icon, by its id (utils/data/faqData.js)
const TOPIC_ICONS = {
  'faq-your-map': MAP_MARKED_ICON,
  'faq-privacy': SHIELD_ICON,
  'faq-photos': CAMERA_ICON,
  'faq-plans': CREDIT_CARD_ICON,
  'faq-account': USER_CIRCLE_ICON,
};

/**
 * The FAQ's topics (17 Dec 2026, the user's design: "Browse topics" beside the questions): a paper
 * navy card with a compass between two lines over its heading, then each group as a cream pill
 * linking to it (`/faq#<group>`, which shows that group: FaqComponent), its icon in a ring, its
 * title and an arrow. The group showing (`current`) is the site's chosen tab, burgundy with a
 * gold edge (styles/faq.css), marked `aria-current`. Beside the questions from lg; above them before, two to a row from sm.
 */
function FaqTopics({ groups, current, className = '' }) {
  return (
    <nav aria-labelledby='faq-topics-title' className={`faq-card grid content-start gap-5 px-4 py-7 sm:px-5 ${className}`} data-faq-topics=''>
      <header className='grid justify-items-center gap-3'>
        <span aria-hidden='true' className='grid w-full grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3 px-6'>
          <span className='h-px bg-atlas-gold-muted' />
          <SvgIcon icon={COMPASS_ICON} className='size-7 text-atlas-gold' />
          <span className='h-px bg-atlas-gold-muted' />
        </span>
        <h2 id='faq-topics-title' className='text-sm font-semibold uppercase tracking-xl sm:text-base'>
          Browse topics
        </h2>
      </header>
      <ul className='grid gap-2.5 sm:grid-cols-2 lg:grid-cols-1'>
        {groups.map((group) => (
          <li key={group.id} className='grid'>
            <Link
              to={`#${group.id}`}
              aria-current={group.id === current ? 'true' : undefined}
              className='faq-topic grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 py-2 pl-2 pr-4 font-semibold'
            >
              <span aria-hidden='true' className='faq-topic-icon grid size-9 place-items-center rounded-full'>
                <SvgIcon icon={TOPIC_ICONS[group.id] || COMPASS_ICON} className='size-4.5' />
              </span>
              <span>{group.title}</span>
              <SvgIcon icon={CHEVRON_RIGHT_ICON} className='size-3' />
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}

export default FaqTopics;
