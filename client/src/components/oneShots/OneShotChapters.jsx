import React, { useId } from 'react';
// Components
import OneShotGroupIcon from './OneShotGroupIcon';
// Styles
import '@/styles/stubTicket.css';

// A ticket's punched notch, its middle on the stub's 2px dashed line (3.5rem across), cut to the
// half inside the ticket by the ticket's overflow-hidden, as a challenge's leaderboard rows
const NOTCH = 'stub-ticket-notch absolute left-[calc(3.5rem-1px-0.625rem)] size-5 rounded-full';

/**
 * A Life's One Shots list's chapter index: each group of the list a slim ticket (22 Dec 2026, the
 * user's pick from the design lab's "Chapter lists", option 2; one box with a row each until
 * then, from 17 Dec 2026): its icon (OneShotGroupIcon) on a stub behind a dashed perforation
 * punched at both ends, its name, and with `ticked` how many of it are ticked, "2/8". Pressing one
 * shows that chapter: beside the index on wide screens, where the one showing is a burgundy ticket
 * with the brighter gold edge (`aria-current`, `stub-ticket-chosen`), or in the index's place on
 * a phone, with a way back. A button's name is its chapter's alone, the count its description
 * ("2 of 8 ticked"). `list` is the list, `groups` its oneShotGroups, `value` the chapter showing,
 * `onChoose(group)`, `ticked` the ticks by item key (a Map or Set); `buttonId(group)` gives each
 * row's id (the panel hands focus back to it) and `controls` the chapter's.
 */
function OneShotChapters({ list, groups, value, onChoose, ticked, buttonId, controls, label = 'Chapters' }) {
  const uid = useId();

  return (
    <nav aria-label={label} data-one-shot-chapters={list}>
      <ul className='grid gap-2.5'>
        {groups.map((group) => {
          const chosen = group.group === value;
          const nameId = `${uid}-${group.group}-name`;
          const countId = `${uid}-${group.group}-count`;
          const have = ticked ? group.items.filter((item) => ticked.has(item.key)).length : null;
          return (
            <li
              key={group.group}
              // A shade lighter under the pointer (`stub-ticket-link`), the one showing a little brighter
              className={`stub-ticket stub-ticket-slim relative grid overflow-hidden ${chosen ? 'stub-ticket-chosen nophone:hover:brightness-110' : 'stub-ticket-link'}`}
              data-one-shot-ticket={chosen ? 'chosen' : ''}
            >
              <button
                type='button'
                id={buttonId ? buttonId(group.group) : undefined}
                onClick={() => onChoose(group.group)}
                aria-current={chosen ? 'true' : undefined}
                aria-controls={controls}
                aria-labelledby={nameId}
                aria-describedby={have === null ? undefined : countId}
                data-one-shot-chapter={`${list}:${group.group}`}
                data-ticket-open=''
                // The keyboard's ring inside the ticket, as it cuts off anything outside it
                className='grid w-full cursor-pointer grid-cols-[3.5rem_minmax(0,1fr)_auto] items-center rounded-[11px] text-left text-base leading-snug text-atlas-cream focus-visible:outline-offset-[-3px] phone:text-lg'
              >
                <span aria-hidden='true' className='grid h-full place-items-center border-r-2 border-dashed border-atlas-gold-muted py-2.5' data-one-shot-stub=''>
                  <OneShotGroupIcon list={list} group={group.group} className='h-7 w-8 text-atlas-gold phone:h-8' />
                </span>
                <span id={nameId} className='px-3 py-2.5 font-semibold'>
                  {group.label}
                </span>
                {have === null ? (
                  <span />
                ) : (
                  <span className='pr-4 text-sm text-atlas-gold tabular-nums' data-one-shot-chapter-count=''>
                    <span aria-hidden='true'>
                      {have}/{group.items.length}
                    </span>
                    <span id={countId} className='sr-only'>
                      {have} of {group.items.length} ticked
                    </span>
                  </span>
                )}
              </button>
              {/* The perforation's punched ends, showing the panel's navy */}
              <span aria-hidden='true' className={`${NOTCH} -top-2.5`} />
              <span aria-hidden='true' className={`${NOTCH} -bottom-2.5`} />
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

export default OneShotChapters;
