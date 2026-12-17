import React from 'react';
// Icons
import { FaChevronRight } from 'react-icons/fa';
// Components
import OneShotGroupIcon from './OneShotGroupIcon';

/**
 * A Life's One Shots list's chapter index (17 Dec 2026, the user's redesign): one box with a gold
 * edge, each group of the list a row of it the box's whole width, its icon (OneShotGroupIcon), its
 * name and an arrow, thin gold lines between them. Pressing one shows that chapter: beside the
 * index on wide screens, where the one showing is burgundy edge to edge (`aria-current`; the same
 * day, the user's wish: a rounded pill floating between the lines "doesn't look good", so as
 * drawn), or in the index's place on a phone, with a way back. `list` is the list, `groups` its
 * oneShotGroups, `value` the chapter showing, `onChoose(group)`; `buttonId(group)` gives each
 * row's id (the panel hands focus back to it) and `controls` the chapter's.
 */
function OneShotChapters({ list, groups, value, onChoose, buttonId, controls, label = 'Chapters' }) {
  return (
    <nav aria-label={label} data-one-shot-chapters={list}>
      <ul className='grid divide-y divide-atlas-gold-muted/40 overflow-hidden rounded-lg border border-atlas-gold-muted bg-atlas-deep/40'>
        {groups.map((group) => {
          const chosen = group.group === value;
          return (
            <li key={group.group} className='grid'>
              <button
                type='button'
                id={buttonId ? buttonId(group.group) : undefined}
                onClick={() => onChoose(group.group)}
                aria-current={chosen ? 'true' : undefined}
                aria-controls={controls}
                data-one-shot-chapter={`${list}:${group.group}`}
                // The one showing burgundy beside its chapter (wide screens only: on a phone the
                // index is all there is until one is pressed). The focus ring inside the row, as
                // the box cuts off anything outside it
                className={`grid w-full cursor-pointer grid-cols-[2.75rem_minmax(0,1fr)_auto] items-center gap-3 px-3 py-2.5 text-left text-base leading-snug text-atlas-cream transition hover:bg-atlas-gold/10 focus-visible:outline-offset-[-3px] motion-reduce:transition-none phone:text-lg ${
                  chosen ? 'nophone:bg-linear-to-b nophone:from-(--atlas-red-top) nophone:to-(--atlas-red) nophone:hover:brightness-110' : ''
                }`}
              >
                <OneShotGroupIcon list={list} group={group.group} className='h-8 w-11 text-atlas-gold phone:h-9' />
                <span>{group.label}</span>
                <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' />
              </button>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

export default OneShotChapters;
