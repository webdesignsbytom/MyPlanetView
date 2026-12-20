import React, { useState } from 'react';
// Constants
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
// Components
import AppLink from '@/components/common/AppLink';
import LinedKicker from '@/components/common/LinedKicker';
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
    <section aria-labelledby='challenge-questions-heading' className='faq-card grid content-start gap-6 px-4 py-8 sm:px-10 sm:py-10' data-challenge-questions=''>
      <header className='grid justify-items-start gap-3 px-1 sm:px-0'>
        <LinedKicker size='small' className='text-atlas-gold'>
          {`${CHALLENGE_QUESTIONS.length} questions`}
        </LinedKicker>
        <h2 id='challenge-questions-heading' className='text-3xl font-bold leading-tight sm:text-4xl'>
          How challenges work
        </h2>
        <p className='faq-muted max-w-prose leading-relaxed'>What they can count, how to start one and how the leaderboard keeps up.</p>
      </header>
      <div className='grid gap-3'>
        {CHALLENGE_QUESTIONS.map(({ id, question, answer }) => (
          <div key={id} data-challenge-question={id} className='grid'>
            <FaqItem id={id} question={question} answer={answer} isOpen={openId === id} onToggle={toggle} />
          </div>
        ))}
      </div>
      <p className='px-1 leading-relaxed sm:px-0'>
        More questions? <AppLink to={FAQ_PAGE_URL} label='Read the FAQ' />
      </p>
    </section>
  );
}

export default ChallengeQuestions;
