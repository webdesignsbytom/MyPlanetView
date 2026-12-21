import React, { useState } from 'react';
// Data
import { guideQuestions } from '@/utils/countries/countriesIndexWords';
import { GLOBE_ICON } from '@/utils/data/svgIcons';
// Components
import FaqCard from '@/components/faq/FaqCard';
import FaqItem from '@/components/faq/FaqItem';
// Styles: the FAQ page's cards and questions
import '@/styles/faq.css';

// Each question's own id, `faq-` first as the FAQ page's are (an ad blocker's page rules can hide
// an element by the start of its id)
const questionId = (id) => `faq-countries-${id}`;

/**
 * "Questions about the guides" on the guides' index (19 Dec 2026, the user's wish: more words for
 * search engines): the FAQ page's own card and rows (FaqItem), as the Pricing page's questions, one
 * answer open at a time, all closed in the first render. Closed answers stay in the HTML, so
 * crawlers read every one; no FAQ markup (the SEO playbook's M4). `published` is how many guides
 * are published, `months` whether the month pages are.
 */
function CountriesQuestions({ published, months = false }) {
  const questions = guideQuestions({ published, months });
  const [openId, setOpenId] = useState(null);
  const toggle = (id) => setOpenId((open) => (open === id ? null : id));

  return (
    <FaqCard headingId='countries-questions-heading' title={questions.title} count={questions.items.length} icon={GLOBE_ICON} data-countries-questions=''>
      {questions.items.map(({ id, question, answer }, i) => (
        <div key={id} data-countries-question={id} className='grid'>
          <FaqItem id={questionId(id)} index={i} question={question} answer={answer} isOpen={openId === questionId(id)} onToggle={toggle} />
        </div>
      ))}
    </FaqCard>
  );
}

export default CountriesQuestions;
