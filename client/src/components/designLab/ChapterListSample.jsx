import React, { useMemo, useState } from 'react';
// Icons
import { FaChevronRight } from 'react-icons/fa';
// Utils
import { oneShotGroups } from '@/utils/oneShots/oneShotWords';
import { topicPillClass } from '@/utils/layout/topicPills';
// Components
import OneShotChapters from '@/components/oneShots/OneShotChapters';
import OneShotGroupIcon from '@/components/oneShots/OneShotGroupIcon';
import { TopicPillParts } from '@/components/common/TopicNav';
// Styles
import '@/styles/chapterLab.css';
import '@/styles/faq.css';

// The list every design is drawn with: the one in the user's picture
const LIST = 'JOURNEYS';
// Made-up counts of what's been done in each chapter, for the designs that show them
const SAMPLE_DONE = Object.freeze({ rail: 2, foot: 1, road: 0, water: 3, lines: 2, thrills: 1 });
// The same as ticks, for the site's own index: the first few of each chapter
const SAMPLE_TICKED = new Set(oneShotGroups(LIST).flatMap((group) => group.items.slice(0, SAMPLE_DONE[group.group] ?? 0).map((item) => item.key)));
// The site's chosen colour
const BURGUNDY = 'bg-linear-to-b from-(--atlas-red-top) to-(--atlas-red) text-atlas-cream';
// The keyboard's ring inside a row, as the box round it may cut off anything outside
const RING_INSIDE = 'focus-visible:outline-offset-[-3px]';
const ICON = 'h-7 w-9 text-atlas-gold';

/**
 * One design of the design lab's "Chapter lists" (utils/designLab/chapterOptions.js; 22 Dec 2026,
 * the user's wish): Life's One Shots' chapter index, drawn with the Journeys list, on the map
 * panel's navy at the index's width. Pressing a chapter shows it as chosen (burgundy in every
 * design); nothing else happens. `design` is the design's id, `name` names its list for screen
 * readers, as every sample is a list of chapters.
 */
function ChapterListSample({ design, name }) {
  const groups = useMemo(() => oneShotGroups(LIST), []);
  const [value, setValue] = useState(groups[0].group);
  const label = `Chapters: ${name}`;

  // Each row's button: the chapter it is, whether it's showing, and pressing it
  const rowProps = (group) => ({
    type: 'button',
    onClick: () => setValue(group.group),
    'aria-current': group.group === value ? 'true' : undefined,
    'data-lab-chapter': group.group,
  });
  const icon = (group, className = ICON) => <OneShotGroupIcon list={LIST} group={group.group} className={className} />;
  const done = (group) => SAMPLE_DONE[group.group] ?? 0;

  let list;
  if (design === 'box') {
    // The index as it was until 22 Dec 2026, kept here to compare
    list = (
      <ul className='grid divide-y divide-atlas-gold-muted/40 overflow-hidden rounded-lg border border-atlas-gold-muted bg-atlas-deep/40'>
        {groups.map((group) => (
          <li key={group.group} className='grid'>
            <button
              {...rowProps(group)}
              className={`grid w-full cursor-pointer grid-cols-[2.75rem_minmax(0,1fr)_auto] items-center gap-3 px-3 py-2.5 text-left text-base leading-snug text-atlas-cream transition hover:bg-atlas-gold/10 ${RING_INSIDE} ${group.group === value ? 'bg-linear-to-b from-(--atlas-red-top) to-(--atlas-red) hover:brightness-110' : ''}`}
            >
              {icon(group, 'h-8 w-11 text-atlas-gold')}
              <span>{group.label}</span>
              <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' />
            </button>
          </li>
        ))}
      </ul>
    );
  } else if (design === 'tickets') {
    // The site's own (the user's pick), with the made-up ticks
    list = <OneShotChapters list={LIST} groups={groups} value={value} onChoose={setValue} ticked={SAMPLE_TICKED} label={label} />;
  } else if (design === 'stamps') {
    list = (
      <ul className='grid divide-y divide-dashed divide-atlas-gold-muted/70'>
        {groups.map((group, i) => {
          const chosen = group.group === value;
          return (
            <li key={group.group} className='grid py-1.5'>
              <button
                {...rowProps(group)}
                className={`grid cursor-pointer grid-cols-[3.5rem_minmax(0,1fr)_auto] items-center gap-3 rounded-lg px-2 py-1.5 text-left font-semibold leading-snug text-atlas-cream transition hover:bg-atlas-gold/10 ${chosen ? `${BURGUNDY} hover:bg-transparent hover:brightness-110` : ''}`}
              >
                <span
                  aria-hidden='true'
                  className={`grid size-13 place-items-center rounded-full border-4 border-double border-atlas-gold ${chosen ? 'bg-atlas-gold text-atlas-deep' : 'text-atlas-gold'} ${i % 2 ? 'rotate-6' : '-rotate-6'}`}
                >
                  {icon(group, 'h-6 w-7')}
                </span>
                <span>{group.label}</span>
                <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' />
              </button>
            </li>
          );
        })}
      </ul>
    );
  } else if (design === 'contents') {
    list = (
      <ol className='grid gap-1'>
        {groups.map((group, i) => {
          const chosen = group.group === value;
          return (
            <li key={group.group} className='grid'>
              <button
                {...rowProps(group)}
                className={`grid cursor-pointer grid-cols-[2.75rem_minmax(0,1fr)] items-center gap-3 py-2 pl-2 pr-7 text-left text-atlas-cream transition ${RING_INSIDE} ${chosen ? 'lab-chapter-ribbon' : 'rounded-md hover:bg-atlas-gold/10'}`}
              >
                {icon(group, `h-7 w-10 ${chosen ? 'text-atlas-gold-bright' : 'text-atlas-gold'}`)}
                <span className='grid'>
                  <span className={`text-2xs font-bold uppercase tracking-xl ${chosen ? 'text-atlas-gold-bright' : 'text-atlas-gold'}`}>Chapter {i + 1}</span>
                  <span className='grid grid-cols-[auto_minmax(1rem,1fr)_auto] items-end gap-2'>
                    <span className='font-semibold leading-snug'>{group.label}</span>
                    <span aria-hidden='true' className='mb-1.5 border-b-2 border-dotted border-atlas-gold-muted' />
                    <span className='text-sm tabular-nums'>{group.items.length}</span>
                  </span>
                </span>
              </button>
            </li>
          );
        })}
      </ol>
    );
  } else if (design === 'tags') {
    list = (
      <ul className='grid gap-2'>
        {groups.map((group) => (
          <li key={group.group} className='grid'>
            <button
              {...rowProps(group)}
              className={`lab-chapter-tag grid cursor-pointer grid-cols-[1.5rem_2.5rem_minmax(0,1fr)_auto] items-center gap-2 py-2.5 pl-3 pr-4 text-left font-semibold leading-snug text-atlas-cream ${RING_INSIDE}`}
            >
              {/* The eyelet, showing the panel's navy through it */}
              <span aria-hidden='true' className='size-3.5 rounded-full border-2 border-atlas-gold bg-(--set-card,var(--atlas-panel))' />
              {icon(group, 'h-7 w-9 text-atlas-gold')}
              <span>{group.label}</span>
              <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' />
            </button>
          </li>
        ))}
      </ul>
    );
  } else if (design === 'board') {
    list = (
      <ul className='grid divide-y divide-atlas-gold-muted/30 overflow-hidden rounded-lg border border-atlas-gold-muted bg-[color-mix(in_srgb,var(--atlas-deep)_65%,var(--atlas-shadow))]'>
        {groups.map((group, i) => {
          const chosen = group.group === value;
          return (
            <li key={group.group} className='grid'>
              <button
                {...rowProps(group)}
                className={`grid cursor-pointer grid-cols-[2.25rem_2.25rem_minmax(0,1fr)_auto] items-center gap-2.5 px-2.5 py-2 text-left text-atlas-cream transition ${RING_INSIDE} ${chosen ? `${BURGUNDY} hover:brightness-110` : 'hover:bg-atlas-gold/10'}`}
              >
                {/* The number on a flap, split across its middle */}
                <span
                  aria-hidden='true'
                  className='relative grid h-8 w-9 place-items-center rounded-sm bg-atlas-gold text-sm font-bold text-atlas-deep tabular-nums after:absolute after:inset-x-0 after:top-1/2 after:h-px after:bg-(--atlas-deep)/15'
                >
                  {String(i + 1).padStart(2, '0')}
                </span>
                {icon(group, 'h-6 w-8 text-atlas-gold')}
                <span className='text-sm font-semibold uppercase leading-snug tracking-wider'>{group.label}</span>
                <span className='grid justify-items-end text-sm tabular-nums text-atlas-gold-bright'>
                  {chosen ? <span className='text-2xs font-bold uppercase tracking-xl text-atlas-cream'>Now</span> : null}
                  <span>
                    {done(group)}/{group.items.length}
                  </span>
                </span>
              </button>
            </li>
          );
        })}
      </ul>
    );
  } else if (design === 'route') {
    list = (
      <div className='relative grid'>
        {/* The route, from the first stop to the last */}
        <span aria-hidden='true' className='absolute bottom-8 left-[calc(1.85rem-1px)] top-8 border-l-2 border-dashed border-atlas-gold-muted' />
        <ol className='relative grid gap-1'>
          {groups.map((group) => {
            const chosen = group.group === value;
            return (
              <li key={group.group} className='grid'>
                <button
                  {...rowProps(group)}
                  className={`group grid cursor-pointer grid-cols-[3.25rem_minmax(0,1fr)] items-center gap-2 rounded-lg py-1.5 pl-1 pr-2 text-left font-semibold leading-snug text-atlas-cream ${RING_INSIDE}`}
                >
                  <span
                    aria-hidden='true'
                    className={`grid size-12 place-items-center rounded-full border-2 border-atlas-gold ${chosen ? BURGUNDY : 'bg-(--set-card,var(--atlas-panel)) group-hover:bg-atlas-raised'}`}
                  >
                    {icon(group, 'h-6 w-7 text-atlas-gold')}
                  </span>
                  <span
                    className={`justify-self-start rounded-full border px-3 py-1 transition ${chosen ? `${BURGUNDY} border-atlas-gold` : 'border-transparent group-hover:bg-atlas-gold/10'}`}
                  >
                    {group.label}
                  </span>
                </button>
              </li>
            );
          })}
        </ol>
      </div>
    );
  } else {
    // Pills, as the FAQ's topics and the account page's index (styles/faq.css)
    list = (
      <ul className='grid gap-2'>
        {groups.map((group) => (
          <li key={group.group} className='grid'>
            <button {...rowProps(group)} className={`${topicPillClass()} w-full cursor-pointer text-left`}>
              <TopicPillParts icon={icon(group, 'h-5 w-6')}>{group.label}</TopicPillParts>
            </button>
          </li>
        ))}
      </ul>
    );
  }

  return (
    // The map's panels are navy in light mode and dark, so the sample is too
    <div data-keep-navy='' className='atlas-card grid w-full max-w-[20rem] p-4' data-lab-chapters={design}>
      {design === 'tickets' ? list : <nav aria-label={label}>{list}</nav>}
    </div>
  );
}

export default ChapterListSample;
