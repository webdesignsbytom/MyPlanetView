import React, { useState } from 'react';
// Constants
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
// Data
import { DEFAULT_CURRENCY } from '@/utils/constants/plans';
import { pricingQuestionsFor } from '@/utils/data/pricingData';
// Components
import AppLink from '@/components/common/AppLink';
import LinedKicker from '@/components/common/LinedKicker';
import FaqItem from '@/components/faq/FaqItem';
// Styles: the FAQ page's cards and questions
import '@/styles/faq.css';

// Each question's own id, `faq-` first as the FAQ page's are (an ad blocker's page rules can hide
// an element by the start of its id)
const questionId = (id) => `faq-pricing-${id}`;

/**
 * The plans' questions, each answered in full (19 Dec 2026, the user's wish: more words explaining
 * the plans, for people and search engines; then "we have a faq design on the faq page"): the FAQ
 * page's own card, its count between gold lines, its h2 and its questions as the FAQ's rows
 * (FaqItem), one answer open at a time, all closed in the first render, and the FAQ's plans for
 * anything else. Closed answers stay in the HTML, so crawlers read every one. No FAQ markup: the
 * page's own words are what's read (the SEO playbook's M4: Google's FAQ results have ended).
 */
function PricingQuestions({ currency = DEFAULT_CURRENCY }) {
  const pricingQuestions = pricingQuestionsFor(currency);
  const [openId, setOpenId] = useState(null);
  const toggle = (id) => setOpenId((open) => (open === id ? null : id));
  const count = pricingQuestions.items.length;

  return (
    <section
      aria-labelledby='pricing-questions-heading'
      className='faq-card grid content-start gap-6 px-4 py-8 sm:px-10 sm:py-10'
      data-pricing-questions=''
    >
      <header className='grid justify-items-start gap-3 px-1 sm:px-0'>
        <LinedKicker size='small' className='text-atlas-gold'>
          {`${count} questions`}
        </LinedKicker>
        <h2 id='pricing-questions-heading' className='text-3xl font-bold leading-tight sm:text-4xl'>
          {pricingQuestions.title}
        </h2>
        <p className='faq-muted max-w-prose leading-relaxed'>What people ask before they choose a plan, answered.</p>
      </header>
      <div className='grid gap-3'>
        {pricingQuestions.items.map(({ id, question, answer }) => (
          <div key={id} data-pricing-question={id} className='grid'>
            <FaqItem id={questionId(id)} question={question} answer={answer} isOpen={openId === questionId(id)} onToggle={toggle} />
          </div>
        ))}
      </div>
      <p className='px-1 leading-relaxed sm:px-0'>
        More questions? <AppLink to={`${FAQ_PAGE_URL}#faq-plans`} label='Read the FAQ on plans and prices' />
      </p>
    </section>
  );
}

export default PricingQuestions;
