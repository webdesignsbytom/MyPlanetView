import React, { useId } from 'react';
import { FaCheck, FaChevronDown, FaLock } from 'react-icons/fa';

/**
 * One step of the photo scan's card (22 Dec 2026, the user's wish: the steps were a long column of
 * cards, "especially on phones"; now one card, each step's header always there and one step open
 * at a time, the page opening the next as each is done). The header is a button in an h2 that
 * opens and closes it: its number (or `icon`), a tick once `done`, its title and a line, `summary`
 * once done, else `lockedNote` while `locked` (then it can't be opened). The open step's header
 * is on the lighter strip, as a card's title, with the gold rule under it. The body stays in the
 * page while closed (hidden), so nothing in it starts again. `headerRef` is the header button, for
 * the page to focus a step it opens by itself.
 */
function ScanStep({ id, number = null, icon = null, title, open, done = false, locked = false, summary = '', lockedNote = '', onToggle, headerRef, children }) {
  const uid = useId();
  const buttonId = `${uid}-header`;
  const bodyId = `${uid}-body`;
  const line = locked ? lockedNote : done ? summary : '';
  return (
    <section className='grid border-t border-dashed border-atlas-gold-muted first:border-t-0' data-scan-step={id} data-step-open={open ? 'true' : 'false'} data-step-done={done ? 'true' : 'false'}>
      <h2 className={open ? 'paper-aged grid' : 'grid'}>
        <button
          ref={headerRef}
          id={buttonId}
          type='button'
          aria-expanded={open}
          aria-controls={bodyId}
          disabled={locked}
          onClick={onToggle}
          className='grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 px-5 py-4 text-left enabled:cursor-pointer enabled:hover:bg-atlas-raised/40 disabled:opacity-60 sm:px-8'
          data-scan-step-header={id}
        >
          <span
            aria-hidden='true'
            className={`grid size-9 place-items-center rounded-full border text-sm font-semibold ${
              done ? 'border-atlas-gold bg-atlas-gold text-atlas-deep' : 'border-atlas-gold-muted text-atlas-gold'
            }`}
          >
            {done ? <FaCheck /> : (icon ?? number)}
          </span>
          <span className='grid min-w-0 gap-0.5'>
            <span className='text-lg uppercase leading-tight tracking-wide text-atlas-title'>{title}</span>
            {line ? (
              <span className='text-sm normal-case opacity-80' data-scan-step-line>
                {line}
              </span>
            ) : null}
          </span>
          {locked ? (
            <FaLock aria-hidden='true' className='text-atlas-gold-muted' />
          ) : (
            <FaChevronDown aria-hidden='true' className={`text-atlas-gold transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`} />
          )}
        </button>
        {open ? <span aria-hidden='true' className='atlas-rule h-px' /> : null}
      </h2>
      <div id={bodyId} role='region' aria-labelledby={buttonId} hidden={!open} className='grid min-w-0 content-start gap-4 px-5 pb-6 pt-5 sm:px-8'>
        {children}
      </div>
    </section>
  );
}

export default ScanStep;
