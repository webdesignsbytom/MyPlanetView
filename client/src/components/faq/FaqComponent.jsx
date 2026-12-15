import React, { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
// Data
import { faqGroups, faqsArray } from '@/utils/data/faqData';
// Components
import FaqItem from './FaqItem';

const FAQ_IDS = new Set(faqsArray.map((faq) => faq.id));

// The question a #hash names, if it names one
function questionIn(hash) {
  let id = hash.slice(1);
  try {
    id = decodeURIComponent(id);
  } catch {
    // keep it as written
  }
  return FAQ_IDS.has(id) ? id : null;
}

/**
 * The questions in groups under small headings (3 Dec 2026, the user's wish), one column of
 * paper cards, with the topics as a row of links above them; one answer open at a time. A link
 * to a question (`/faq#faq-who-can-see-my-map`, the pictures' captions) opens it:
 * FocusMainOnRouteChange scrolls to it and focuses the page, then focus moves to the question's
 * button. The first render has every answer closed, as the pre-rendered page does.
 */
function FaqComponent() {
  const [openId, setOpenId] = useState(null);
  const { hash, key } = useLocation();

  useEffect(() => {
    const id = questionIn(hash);
    if (!id) return undefined;
    setOpenId(id);
    // Two frames: after the route change's own scroll and focus (FocusMainOnRouteChange)
    let frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => document.getElementById(`${id}-question`)?.focus({ preventScroll: true }));
    });
    return () => cancelAnimationFrame(frame);
  }, [hash, key]);

  const toggleFaq = (id) => {
    setOpenId((current) => (current === id ? null : id));
  };

  return (
    <div className='mx-auto grid w-full max-w-4xl gap-10'>
      <nav aria-label='Topics' data-faq-topics=''>
        {/* Two to a row on phones, the odd one out across the row; all in one row from md */}
        <ul className='grid grid-cols-2 gap-2 md:grid-cols-[repeat(5,auto)] md:justify-center md:gap-3'>
          {faqGroups.map((group) => (
            <li key={group.id} className='grid last:odd:col-span-2 md:last:odd:col-span-1'>
              <Link
                to={`#${group.id}`}
                className='grid place-items-center whitespace-nowrap rounded-full border border-atlas-gold bg-atlas-panel px-3 py-2.5 text-center text-sm font-semibold sm:px-5 text-atlas-cream shadow-lift-sm transition hover:bg-atlas-gold hover:text-atlas-panel [&:focus-visible:not([data-pointer-focus])]:bg-atlas-gold [&:focus-visible:not([data-pointer-focus])]:text-atlas-panel'
              >
                {group.title}
              </Link>
            </li>
          ))}
        </ul>
      </nav>

      {faqGroups.map((group) => (
        <section key={group.id} id={group.id} aria-labelledby={`${group.id}-title`} className='grid scroll-mt-6 gap-4' data-faq-group={group.id}>
          <header className='grid gap-2'>
            <h2 id={`${group.id}-title`} className='text-2xl uppercase leading-tight tracking-wide text-atlas-title'>
              {group.title}
            </h2>
            <span aria-hidden='true' className='atlas-rule h-px' />
          </header>
          <div className='grid gap-3'>
            {group.faqs.map((faq) => (
              <FaqItem
                key={faq.id}
                id={faq.id}
                question={faq.question}
                answer={faq.answer}
                links={faq.links}
                shortcuts={faq.shortcuts}
                isOpen={openId === faq.id}
                onToggle={toggleFaq}
              />
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}

export default FaqComponent;
