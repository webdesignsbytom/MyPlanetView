import React, { useState } from 'react';
// Constants
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
import { FLAG_CHECKERED_ICON } from '@/utils/data/svgIcons';
// Components
import AppLink from '@/components/common/AppLink';
import FaqCard from '@/components/faq/FaqCard';
import FaqItem from '@/components/faq/FaqItem';
// Utils
import { CHALLENGE_QUESTIONS } from '@/utils/challenges/challengeWords';
// Styles: the FAQ page's cards and questions
import '@/styles/faq.css';

/**
 * "How challenges work" (20 Dec 2026, the user's wish: "the challenges page will need a faq on how
 * they work and how to use them"): the FAQ page's own card, as the Pricing page's and the guides'
 * index's questions are, its count between gold lines, its h2 and its questions as the FAQ's rows
 * (FaqItem), one answer open at a time, all closed in the first render. Every answer is true of
 * what's built (utils/challenges/challengeWords.js CHALLENGE_QUESTIONS).
 */
function ChallengeQuestions() {
  const [openId, setOpenId] = useState(null);
  const toggle = (id) => setOpenId((open) => (open === id ? null : id));
  return (
    <FaqCard
      headingId='challenge-questions-heading'
      title='How challenges work'
      intro='What they can count, how to start one and how the leaderboard keeps up.'
      count={CHALLENGE_QUESTIONS.length}
      icon={FLAG_CHECKERED_ICON}
      data-challenge-questions=''
      footer={(
        <p className='leading-relaxed'>
          More questions? <AppLink to={FAQ_PAGE_URL} label='Read the FAQ' />
        </p>
      )}
    >
      {CHALLENGE_QUESTIONS.map(({ id, question, answer }, i) => (
        <div key={id} data-challenge-question={id} className='grid'>
          <FaqItem id={id} index={i} question={question} answer={answer} isOpen={openId === id} onToggle={toggle} />
        </div>
      ))}
    </FaqCard>
  );
}

export default ChallengeQuestions;
