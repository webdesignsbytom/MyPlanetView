import React, { useState } from 'react';
// Constants
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
// Data
import { homeQuestions } from '@/utils/data/homeData';
import { QUESTION_CIRCLE_ICON } from '@/utils/data/svgIcons';
// Components
import AppLink from '@/components/common/AppLink';
import FaqCard from '@/components/faq/FaqCard';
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
    <FaqCard
      headingId='home-questions-heading'
      title={homeQuestions.title}
      intro={homeQuestions.intro}
      count={homeQuestions.items.length}
      icon={QUESTION_CIRCLE_ICON}
      data-home-questions=''
      footer={
        <p className='leading-relaxed'>
          More questions? <AppLink to={FAQ_PAGE_URL} label={homeQuestions.more} />
        </p>
      }
    >
      {homeQuestions.items.map(({ id, question, answer }, i) => (
        <div key={id} data-home-question={id} className='grid'>
          <FaqItem id={questionId(id)} index={i} question={question} answer={answer} isOpen={openId === questionId(id)} onToggle={toggle} />
        </div>
      ))}
    </FaqCard>
  );
}

export default HomeQuestions;
