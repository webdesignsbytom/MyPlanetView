import React, { useId } from 'react';
// Icons
import { FiChevronDown } from 'react-icons/fi';
// Styles
import '@/styles/stubTicket.css';

// The perforation's punched ends, showing the dialog's own colour
const NOTCH = 'stub-ticket-notch absolute z-10 size-5 rounded-full';

/**
 * One of the share dialog's parts, folding open under its row (17 Dec 2026, the user's design and
 * choice), as a slim ticket since 21 Dec 2026 (the user's pick from the design lab: "easy use
 * option 2"): its line icon on a tilted gold rubber stamp on the stub, behind a dashed perforation
 * punched at both ends, its name and a short `summary` under it ("4 people · you’re the owner"),
 * and the arrow on the far right, down to open and up to close, as the site's other folding parts.
 * Open, what it holds goes under a dashed line across the ticket (the stub's lower punch then
 * gone, as the perforation runs into it). The row is the button (the heading's); what it holds
 * stays drawn while folded, so a half-typed address is kept. Its words can't be selected (a
 * double-click highlighted them). `open` and `onToggle` are the dialog's, which keeps one row open
 * at a time (utils/sharing/shareRows.js). The section and its button are named by the row's name
 * alone, the summary the button's description (a name with it made "Save" match "1 saved").
 */
function ShareFoldRow({ id, icon, title, summary = null, open, onToggle, children }) {
  const uid = useId();
  const titleId = `${uid}-title`;
  const bodyId = `${uid}-body`;
  const summaryId = `${uid}-summary`;
  const toggle = () => onToggle(id);
  return (
    <section
      aria-labelledby={titleId}
      data-share-row={id}
      data-open={open ? 'true' : 'false'}
      className='stub-ticket stub-ticket-slim relative grid overflow-hidden'
    >
      <h3 className='grid'>
        <button
          type='button'
          aria-expanded={open}
          aria-controls={bodyId}
          aria-labelledby={titleId}
          aria-describedby={summary ? summaryId : undefined}
          onClick={toggle}
          data-share-row-toggle=''
          className='grid min-h-16 w-full select-none grid-cols-[4.25rem_minmax(0,1fr)_auto] items-stretch text-left'
        >
          <span aria-hidden='true' className='stub-ticket-stub relative grid place-items-center border-r-2 border-dashed py-3' data-share-row-stub=''>
            <span className='grid size-10 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-lg text-atlas-gold'>
              {icon}
            </span>
            <span className={`${NOTCH} -right-2.5 -top-2.5`} />
            {open ? null : <span className={`${NOTCH} -bottom-2.5 -right-2.5`} />}
          </span>
          <span className='grid content-center gap-0.5 py-3 pl-4 pr-2'>
            <span id={titleId} className='text-lg font-semibold leading-tight text-atlas-cream'>
              {title}
            </span>
            {summary ? (
              <span id={summaryId} className='text-sm text-atlas-muted' data-share-row-summary=''>
                {summary}
              </span>
            ) : null}
          </span>
          <FiChevronDown
            aria-hidden='true'
            className={`mr-4 self-center text-xl text-atlas-gold transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`}
          />
        </button>
      </h3>
      <div id={bodyId} hidden={!open} className='grid gap-4 border-t border-dashed border-atlas-gold-muted p-4' data-share-row-body=''>
        {children}
      </div>
    </section>
  );
}

export default ShareFoldRow;
