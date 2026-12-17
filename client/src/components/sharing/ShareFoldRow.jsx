import React, { useId } from 'react';
// Icons
import { FiChevronDown } from 'react-icons/fi';

/**
 * One of the share dialog's rows (17 Dec 2026, the user's design and choice: each folds open under
 * its row): its line icon, its name, a short `summary` beside it ("Owner · Anyone with the link")
 * and an arrow on the far right, down to open and up to close, as the site's other folding
 * sections. The row is the button (the heading's); what it holds stays drawn while folded, so a
 * half-typed address is kept. Its words can't be selected (the user's wish, the same day: a
 * double-click highlighted the rows' names). `open` and `onToggle` are the dialog's, which keeps one row open at
 * a time (17 Dec 2026, the user's wish: "when i open 1 collapsable menu the others should close";
 * utils/sharing/shareRows.js). The section is named by the row's name alone.
 */
function ShareFoldRow({ id, icon, title, summary = null, open, onToggle, children }) {
  const uid = useId();
  const titleId = `${uid}-title`;
  const bodyId = `${uid}-body`;
  const toggle = () => onToggle(id);
  return (
    <section aria-labelledby={titleId} data-share-row={id} data-open={open ? 'true' : 'false'} className='grid border-b border-atlas-gold-muted/60'>
      <h3 className='grid'>
        <button
          type='button'
          aria-expanded={open}
          aria-controls={bodyId}
          onClick={toggle}
          data-share-row-toggle=''
          className='grid min-h-14 w-full select-none grid-cols-[1.75rem_minmax(0,1fr)_auto] items-center gap-x-4 py-3 text-left'
        >
          <span aria-hidden='true' className='grid place-items-center text-2xl text-atlas-gold'>
            {icon}
          </span>
          <span className='grid gap-x-5 gap-y-0.5 sm:grid-cols-[auto_minmax(0,1fr)] sm:items-baseline'>
            <span id={titleId} className='text-xl leading-tight text-atlas-cream'>
              {title}
            </span>
            {summary ? (
              <span className='truncate text-sm text-atlas-muted' data-share-row-summary=''>
                {summary}
              </span>
            ) : null}
          </span>
          <FiChevronDown
            aria-hidden='true'
            className={`text-xl text-atlas-gold transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`}
          />
        </button>
      </h3>
      <div id={bodyId} hidden={!open} className='grid gap-4 pb-5' data-share-row-body=''>
        {children}
      </div>
    </section>
  );
}

export default ShareFoldRow;
