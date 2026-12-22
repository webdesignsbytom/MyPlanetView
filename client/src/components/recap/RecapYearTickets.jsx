import React, { useEffect, useRef, useState } from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
import { FiChevronLeft, FiChevronRight } from 'react-icons/fi';
// Components
import MapIconButton from '@/components/map/MapIconButton';
// Styles
import '@/styles/stubTicket.css';

const NO_ENDS = Object.freeze({ overflow: false, back: false, more: false });
// What an arrow keeps in view of where the row was: about a ticket
const STEP_KEPT = 120;

// A ticket's punched notch, its middle on the stub's 2px dashed line (2rem across), cut to the half
// inside the ticket by its overflow-hidden, as Life's One Shots' chapter tickets
const NOTCH = 'stub-ticket-notch absolute left-[calc(2rem-1px-0.5rem)] size-4 rounded-full';

/**
 * "Your year in travel"'s years as little tickets (22 Dec 2026, the user's wish: "replace the drop
 * down menu with little tickets that have the year on it and they can have 2 rows that scroll down
 * on phones and one row that scrolls on the x axis on bigger screens"): each a slim ticket (the
 * site's, as Life's One Shots' chapters) with a plane on its stub behind a punched perforation and
 * its year, the chosen one burgundy with the brighter gold edge (`aria-pressed`). `years` in the
 * order shown (newest first), `value` the year showing, `onChange(year)`. On a phone two rows,
 * scrolling down for more; wider, one row scrolling sideways, a mouse's wheel moving it too, with
 * no scrollbar but an arrow at each end (the same day, the user's wish: "instead of a scrollbar can
 * we have arrows. if there is nowhere available to scroll then the arrows or one of them is
 * hidden"): over the row's ends, none when the row fits, and one hidden at an end. The chosen year is
 * scrolled into view. A group named "Year" for screen readers.
 */
function RecapYearTickets({ years, value, onChange }) {
  const boxRef = useRef(null);

  // The chosen one in view: in the middle of the row, or at the top of the two rows
  useEffect(() => {
    const box = boxRef.current;
    const ticket = box?.querySelector('[data-recap-year-chosen]');
    if (!ticket) return;
    if (box.scrollWidth > box.clientWidth) box.scrollLeft = Math.max(0, ticket.offsetLeft - (box.clientWidth - ticket.offsetWidth) / 2);
    else if (box.scrollHeight > box.clientHeight) box.scrollTop = Math.max(0, ticket.offsetTop - 4);
  }, [value, years.length]);

  // Which way the one row can still go, for its arrows: none when it all fits
  const [ends, setEnds] = useState(NO_ENDS);
  useEffect(() => {
    const box = boxRef.current;
    if (!box) return undefined;
    const update = () => {
      const max = box.scrollWidth - box.clientWidth;
      const next = { overflow: max > 1, back: box.scrollLeft > 1, more: box.scrollLeft < max - 1 };
      setEnds((was) => (was.overflow === next.overflow && was.back === next.back && was.more === next.more ? was : next));
    };
    update();
    box.addEventListener('scroll', update, { passive: true });
    const observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(update);
    observer?.observe(box);
    return () => {
      box.removeEventListener('scroll', update);
      observer?.disconnect();
    };
  }, [years.length]);

  // An arrow moves the row a view less one ticket, so the last one seen stays in sight
  const move = (way) => {
    const box = boxRef.current;
    const step = way * Math.max(box.clientWidth - STEP_KEPT, STEP_KEPT);
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (box.scrollBy) box.scrollBy({ left: step, behavior: still ? 'auto' : 'smooth' });
    else box.scrollLeft += step;
  };
  // Over the row's end, taking no room of its own, so the tickets start at the far left (the user's
  // report: "the tickets dont start at the far left ... the buttons can just be absolute over the
  // top"); out of sight when there's nowhere to go that way
  const arrow = (way, shown, label, icon) =>
    ends.overflow ? (
      <span
        className={`absolute top-1/2 z-10 hidden -translate-y-1/2 nophone:grid ${way < 0 ? 'left-0' : 'right-0'} ${shown ? '' : 'invisible'}`}
        data-recap-years-arrow={way < 0 ? 'back' : 'more'}
      >
        <MapIconButton quiet small label={label} onClick={() => move(way)} disabled={!shown}>
          {icon}
        </MapIconButton>
      </span>
    ) : null;

  // A wheel turned over the one row moves it sideways, until it reaches an end
  useEffect(() => {
    const box = boxRef.current;
    if (!box) return undefined;
    const onWheel = (e) => {
      const max = box.scrollWidth - box.clientWidth;
      if (max <= 0 || Math.abs(e.deltaX) >= Math.abs(e.deltaY)) return;
      if ((e.deltaY > 0 && box.scrollLeft >= max - 1) || (e.deltaY < 0 && box.scrollLeft <= 0)) return;
      e.preventDefault();
      box.scrollLeft += e.deltaY;
    };
    box.addEventListener('wheel', onWheel, { passive: false });
    return () => box.removeEventListener('wheel', onWheel);
  }, []);

  return (
    // min-w-0: the row scrolls inside the room it's given, never widening what holds it (the user's
    // report: "just the row of tickets should scroll not the whole container")
    <div role='group' aria-label='Year' className='relative grid min-w-0'>
      {arrow(-1, ends.back, 'Newer years', <FiChevronLeft aria-hidden='true' />)}
      {/* Two rows of 2.625rem tickets with their gap, a little room above and below (the user's wish: "a little less y padding"), room either side for their shadows. Rows
          as tall as their tickets (auto-rows-max): each ticket clips its overflow, so the rows could
          otherwise be squeezed to fit the two rows' height, five rows of slivers on a phone */}
      <ul
        ref={boxRef}
        className='relative grid max-h-[6.125rem] auto-rows-max grid-cols-[repeat(auto-fill,minmax(6.5rem,1fr))] gap-2.5 overflow-y-auto px-1.5 py-0.5 nophone:max-h-none nophone:auto-cols-[6.75rem] nophone:grid-flow-col nophone:grid-cols-none nophone:overflow-x-auto nophone:overflow-y-hidden nophone:[scrollbar-width:none] nophone:[&::-webkit-scrollbar]:hidden'
        data-recap-years=''
      >
        {years.map((year) => {
          const chosen = year === value;
          return (
            <li
              key={year}
              className={`stub-ticket stub-ticket-slim relative grid overflow-hidden ${chosen ? 'stub-ticket-picked' : 'stub-ticket-link'}`}
              data-recap-year={year}
              {...(chosen ? { 'data-recap-year-chosen': '' } : {})}
            >
              <button
                type='button'
                aria-pressed={chosen}
                onClick={() => onChange(year)}
                data-ticket-open=''
                // The keyboard's ring inside the ticket, as it cuts off anything outside it
                className='grid h-10 w-full cursor-pointer grid-cols-[2rem_minmax(0,1fr)] items-center rounded-[11px] text-atlas-cream focus-visible:outline-offset-[-3px]'
              >
                <span aria-hidden='true' className='grid h-full place-items-center border-r-2 border-dashed border-atlas-gold-muted text-sm text-atlas-gold'>
                  <FaPlane />
                </span>
                <span className='px-2 text-center font-travel text-lg leading-none'>{year}</span>
              </button>
              {/* The perforation's punched ends, showing the dialog's navy */}
              <span aria-hidden='true' className={`${NOTCH} -top-2`} />
              <span aria-hidden='true' className={`${NOTCH} -bottom-2`} />
            </li>
          );
        })}
      </ul>
      {arrow(1, ends.more, 'Older years', <FiChevronRight aria-hidden='true' />)}
    </div>
  );
}

export default RecapYearTickets;
