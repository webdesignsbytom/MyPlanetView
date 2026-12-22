import React, { useState } from 'react';
// Constants
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
// Data
import { DEFAULT_CURRENCY } from '@/utils/constants/plans';
import { pricingQuestionsFor } from '@/utils/data/pricingData';
import { CREDIT_CARD_ICON } from '@/utils/data/svgIcons';
// Components
import AppLink from '@/components/common/AppLink';
import FaqCard from '@/components/faq/FaqCard';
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
    <FaqCard
      headingId='pricing-questions-heading'
      title={pricingQuestions.title}
      intro='What people ask before they choose a plan, answered.'
      count={count}
      icon={CREDIT_CARD_ICON}
      data-pricing-questions=''
      footer={
        <p className='leading-relaxed'>
          More questions? <AppLink to={`${FAQ_PAGE_URL}#faq-plans`} label='Read the FAQ on plans and prices' />
        </p>
      }
    >
      {pricingQuestions.items.map(({ id, question, answer }, i) => (
        <div key={id} data-pricing-question={id} className='grid'>
          <FaqItem id={questionId(id)} index={i} question={question} answer={answer} isOpen={openId === questionId(id)} onToggle={toggle} />
        </div>
      ))}
    </FaqCard>
  );
}

export default PricingQuestions;
