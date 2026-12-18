import React, { useId, useState } from 'react';
// Icons
import { FaChevronDown } from 'react-icons/fa';
// Utils
import { closedForVisit, rememberFold } from '@/utils/layout/foldForVisit';

/**
 * A panel's section that folds away under its heading: the heading is the button, the name on the
 * left over a dashed rule and an arrow on the far right, down to open and up to close (as the
 * flight log's sections and the badges' groups), the choice kept for the visit under `storageKey`
 * (sessionStorage). The statistics' days away each year and in each country, and the goals (15
 * Dec 2026, the user's wishes). `className` is the section's, `bodyClassName` what it folds;
 * `ruled={false}` leaves out the dashed rule (the goals, the same day: the user's wish, so the
 * heading matches the Badges heading under it); `headingClassName` the heading's lettering (the
 * Strings panel's list, gold and a size smaller, 19 Dec 2026); other `data-*` props go on the section.
 */
const HEADING_LOOK = 'font-travel text-lg uppercase leading-tight tracking-wide text-colour9';

function PanelFoldSection({
  title,
  storageKey,
  className = 'grid gap-4',
  bodyClassName = 'grid gap-4',
  headingClassName = HEADING_LOOK,
  ruled = true,
  children,
  ...data
}) {
  const headingId = useId();
  const bodyId = `${headingId}-body`;
  const [open, setOpen] = useState(() => !closedForVisit(storageKey));
  const toggle = () => {
    rememberFold(storageKey, !open);
    setOpen(!open);
  };
  return (
    <section className={className} aria-labelledby={headingId} {...data}>
      <h3
        id={headingId}
        className={`grid ${headingClassName} ${ruled ? 'border-b-2 border-dashed border-poster-brown/40' : ''}`}
      >
        <button
          type='button'
          aria-expanded={open}
          aria-controls={bodyId}
          onClick={toggle}
          data-fold-toggle=''
          className='grid min-h-9 w-full grid-cols-[minmax(0,1fr)_auto] items-center gap-2 pb-1 text-left uppercase'
        >
          <span>{title}</span>
          <FaChevronDown aria-hidden='true' className={`text-sm transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`} />
        </button>
      </h3>
      <div id={bodyId} hidden={!open} className={bodyClassName}>
        {children}
      </div>
    </section>
  );
}

export default PanelFoldSection;
