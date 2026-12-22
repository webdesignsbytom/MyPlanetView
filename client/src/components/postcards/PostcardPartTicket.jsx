import React, { useId } from 'react';
// Icons
import { FaChevronDown } from 'react-icons/fa';
// Styles: the slim tickets
import '@/styles/stubTicket.css';

// A punched notch where the stub's perforation meets the ticket's edge
const NOTCH = 'stub-ticket-notch absolute left-[calc(3rem-1px-0.4375rem)] z-[2] size-3.5 rounded-full';

/**
 * One part of the postcard maker (22 Dec 2026, the user's pick of the design lab's "Folding
 * tickets"): a slim ticket, its icon (`icon`, a react-icons component) on a stub behind a punched
 * perforation, its name and what's chosen (`summary`), folding open under itself (`open`,
 * `onToggle`). The maker opens one at a time. Its choices (`children`) stay in the page while
 * folded, so a photo on its way keeps uploading.
 */
function PostcardPartTicket({ id, name, icon, summary, open, onToggle, children }) {
  const bodyId = useId();
  const Icon = icon;
  return (
    <li
      className={`stub-ticket stub-ticket-slim relative grid overflow-hidden ${open ? 'stub-ticket-you' : 'stub-ticket-link'}`}
      data-postcard-part={id}
      data-open={open ? 'true' : 'false'}
    >
      <button
        type='button'
        onClick={onToggle}
        aria-expanded={open}
        aria-controls={bodyId}
        data-ticket-open=''
        data-postcard-part-toggle=''
        className='grid w-full grid-cols-[3rem_minmax(0,1fr)_auto] items-center text-left'
      >
        <span aria-hidden='true' className='grid h-full min-h-12 place-items-center text-xl text-atlas-gold'>
          <Icon />
        </span>
        <span className='grid gap-0.5 border-l border-dashed border-atlas-gold-muted px-3 py-2'>
          <span className='font-semibold leading-tight'>{name}</span>
          <span className='line-clamp-1 text-xs opacity-80' data-postcard-part-summary=''>
            {summary}
          </span>
        </span>
        <FaChevronDown aria-hidden='true' className={`mr-3.5 text-xs transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>
      <span aria-hidden='true' className={`${NOTCH} -top-[0.4375rem]`} />
      {/* Open, the perforation stops at the dashed line over the choices: no notch at the foot */}
      {open ? null : <span aria-hidden='true' className={`${NOTCH} -bottom-[0.4375rem]`} />}
      <div id={bodyId} hidden={!open} className='grid gap-3 border-t border-dashed border-atlas-gold-muted px-4 pb-4 pt-3'>
        {children}
      </div>
    </li>
  );
}

export default PostcardPartTicket;
