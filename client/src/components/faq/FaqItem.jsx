import React from 'react';
// Data
import { CHEVRON_DOWN_ICON } from '@/utils/data/svgIcons';
// Components
import AppLink from '@/components/common/AppLink';
import SvgIcon from '@/components/common/SvgIcon';
import ShortcutsTable from '@/components/shortcuts/ShortcutsTable';

/**
 * One question (17 Dec 2026, the user's design): a parchment row with a gold edge, the question
 * (the accordion button, inside the heading) and an arrow in a ring that turns up while it's open,
 * then the answer on lighter paper below a dashed gold line (styles/faq.css). Since 22 Dec 2026
 * (the user's pick from the design lab's FAQ panels: "i like 7 can we use that for any faqs on the
 * site") a tilted gold "Q" rubber stamp before the question, one way then the other down the list
 * (`index`), and a burgundy "A" stamp beside the answer, both hidden from screen readers. Closed answers stay
 * in the HTML, so crawlers and the FAQ structured data still see them. `id` is the card's own (a
 * link to `#<id>` opens it: FaqComponent); `links` go under the answer, outside its words, and so
 * does the map's keyboard shortcuts' table (`shortcuts`; 13 Dec 2026, the user's wish).
 */
function FaqItem({ id, question, answer, links = [], shortcuts = false, isOpen, onToggle, index = 0 }) {
  const questionId = `${id}-question`;
  const answerId = `${id}-answer`;

  return (
    <article id={id} className='faq-question grid scroll-mt-6 overflow-hidden' data-open={isOpen}>
      <h3 className='grid'>
        <button
          type='button'
          id={questionId}
          onClick={() => onToggle(id)}
          aria-expanded={isOpen}
          aria-controls={answerId}
          className='grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 px-4 py-3 text-left text-base font-semibold sm:gap-4 sm:px-5 sm:text-lg'
        >
          {/* Its letter drawn by faq.css, so the button's text is the question alone */}
          <span aria-hidden='true' className={`faq-stamp faq-stamp-q ${index % 2 ? 'rotate-6' : '-rotate-6'}`} data-faq-stamp='q' />
          <span>{question}</span>
          <span aria-hidden='true' className={`faq-chevron grid size-8 place-items-center rounded-full transition-transform ${isOpen ? 'rotate-180' : ''}`}>
            <SvgIcon icon={CHEVRON_DOWN_ICON} className='size-3.5' />
          </span>
        </button>
      </h3>

      <div
        id={answerId}
        role='region'
        aria-labelledby={questionId}
        // Shut, it stays in the page for search engines but out of the Tab order and screen readers:
        // squeezed to no height, its links were reached by Tab unseen (audit 4, X1, 26 Dec 2026)
        inert={!isOpen}
        // Room for the shortcuts' table when it has one: the open answer's height is a limit, as it slides
        className={`faq-answer grid overflow-hidden transition-all duration-300 ${isOpen ? (shortcuts ? 'max-h-[90rem]' : 'max-h-[40rem]') : 'max-h-0'}`}
      >
        <div className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-3 px-4 py-5 sm:gap-4 sm:px-5'>
          <span aria-hidden='true' className='faq-stamp faq-stamp-a -rotate-6' data-faq-stamp='a' />
          <div className='grid min-w-0 max-w-prose gap-3 leading-relaxed'>
          <p data-faq-answer=''>{answer}</p>
          {shortcuts ? <ShortcutsTable caption='Keyboard shortcuts on the map' /> : null}
          {links.length ? (
            <ul className='grid gap-2 sm:grid-flow-col sm:justify-start sm:gap-6' data-faq-links=''>
              {links.map((link) => (
                <li key={link.to}>
                  <AppLink to={link.to} label={link.label} />
                </li>
              ))}
            </ul>
          ) : null}
          </div>
        </div>
      </div>
    </article>
  );
}

export default FaqItem;
