import React from 'react';
// Components
import AppLink from '@/components/common/AppLink';
import ShortcutsTable from '@/components/shortcuts/ShortcutsTable';

/**
 * One question as a piece of travel paperwork: the question on an aged-parchment strip
 * (the accordion button, inside the heading), a stamp-style + / − mark, and the answer
 * on cream paper below a dashed perforation. Closed answers stay in the HTML, so
 * crawlers and the FAQ structured data still see them. `id` is the card's own (a link to
 * `#<id>` opens it: FaqComponent); `links` go under the answer, outside its words, and so does
 * the map's keyboard shortcuts' table (`shortcuts`; 13 Dec 2026, the user's wish).
 */
function FaqItem({ id, question, answer, links = [], shortcuts = false, isOpen, onToggle }) {
  const questionId = `${id}-question`;
  const answerId = `${id}-answer`;

  return (
    <article id={id} className='ticket-edge grid scroll-mt-6 overflow-hidden rounded-lg bg-paper-cream text-colour4'>
      <h3 className='grid'>
        <button
          type='button'
          id={questionId}
          onClick={() => onToggle(id)}
          aria-expanded={isOpen}
          aria-controls={answerId}
          className='paper-aged grid w-full grid-cols-[minmax(0,1fr)_auto] items-center gap-4 px-6 py-4 text-left font-semibold text-poster-ink sm:px-8 sm:text-lg'
        >
          <span>{question}</span>
          <span
            aria-hidden='true'
            className={`grid h-9 w-9 place-items-center rounded-full border-4 border-double border-poster-red font-main text-xl font-bold leading-none text-poster-red transition ${
              isOpen ? 'rotate-0' : '-rotate-12'
            }`}
          >
            {isOpen ? '−' : '+'}
          </span>
        </button>
      </h3>

      <div
        id={answerId}
        role='region'
        aria-labelledby={questionId}
        // Room for the shortcuts' table when it has one: the open answer's height is a limit, as it slides
        className={`grid overflow-hidden transition-all duration-300 ${
          isOpen ? `${shortcuts ? 'max-h-[90rem]' : 'max-h-[40rem]'} border-t-2 border-dashed border-poster-brown` : 'max-h-0'
        }`}
      >
        <div className='grid max-w-prose gap-3 px-6 py-5 leading-relaxed sm:px-8'>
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
    </article>
  );
}

export default FaqItem;
