import React, { useState } from 'react';
// Constants
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
// Data
import { homeQuestions } from '@/utils/data/homeData';
// Components
import AppLink from '@/components/common/AppLink';
import LinedKicker from '@/components/common/LinedKicker';
import FaqItem from '@/components/faq/FaqItem';
// Styles: the FAQ page's cards and questions
import '@/styles/faq.css';

// Each question's own id, `faq-` first as the FAQ page's are (an ad blocker's page rules can hide
// an element by the start of its id)
const questionId = (id) => `faq-home-${id}`;

/**
 * A few questions, each answered shortly (21 Dec 2026, the user's wish: "a small faq"): the FAQ
 * page's own card, its count between gold lines, its h2 and its questions as the FAQ's rows
 * (FaqItem), one answer open at a time, all closed in the first render, then the full FAQ. Closed
 * answers stay in the HTML, so crawlers read every one. No FAQ markup: the FAQ page has its own.
 */
function HomeQuestions() {
  const [openId, setOpenId] = useState(null);
  const toggle = (id) => setOpenId((open) => (open === id ? null : id));

  return (
    <section aria-labelledby='home-questions-heading' className='faq-card grid content-start gap-6 px-4 py-8 sm:px-10 sm:py-10' data-home-questions=''>
      <header className='grid justify-items-start gap-3 px-1 sm:px-0'>
        <LinedKicker size='small' className='text-atlas-gold'>
          {`${homeQuestions.items.length} questions`}
        </LinedKicker>
        <h2 id='home-questions-heading' className='text-3xl font-bold leading-tight sm:text-4xl'>
          {homeQuestions.title}
        </h2>
        <p className='faq-muted max-w-prose leading-relaxed'>{homeQuestions.intro}</p>
      </header>
      <div className='grid gap-3'>
        {homeQuestions.items.map(({ id, question, answer }) => (
          <div key={id} data-home-question={id} className='grid'>
            <FaqItem id={questionId(id)} question={question} answer={answer} isOpen={openId === questionId(id)} onToggle={toggle} />
          </div>
        ))}
      </div>
      <p className='px-1 leading-relaxed sm:px-0'>
        More questions? <AppLink to={FAQ_PAGE_URL} label={homeQuestions.more} />
      </p>
    </section>
  );
}

export default HomeQuestions;
