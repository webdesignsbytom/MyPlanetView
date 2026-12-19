import React from 'react';
import { Link } from 'react-router-dom';
// Data
import { topicPillClass } from '@/utils/layout/topicPills';
import { CAMERA_ICON, COMPASS_ICON, CREDIT_CARD_ICON, MAP_MARKED_ICON, SHIELD_ICON, USER_CIRCLE_ICON } from '@/utils/data/svgIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';
import { TopicPillParts, TopicsHeading } from '@/components/common/TopicNav';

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
 * gold edge (styles/faq.css), marked `aria-current`. Its parts are components/common/TopicNav.jsx,
 * which the account page's index shares. Beside the questions from lg; above them before, two to a row from sm.
 */
function FaqTopics({ groups, current, className = '' }) {
  return (
    <nav aria-labelledby='faq-topics-title' className={`faq-card grid content-start gap-5 px-4 py-7 sm:px-5 ${className}`} data-faq-topics=''>
      <TopicsHeading id='faq-topics-title'>Browse topics</TopicsHeading>
      <ul className='grid gap-2.5 sm:grid-cols-2 lg:grid-cols-1'>
        {groups.map((group) => (
          <li key={group.id} className='grid'>
            <Link to={`#${group.id}`} aria-current={group.id === current ? 'true' : undefined} className={topicPillClass()}>
              <TopicPillParts icon={<SvgIcon icon={TOPIC_ICONS[group.id] || COMPASS_ICON} />}>{group.title}</TopicPillParts>
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}

export default FaqTopics;
