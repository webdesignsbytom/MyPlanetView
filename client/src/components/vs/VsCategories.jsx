import React from 'react';
// Components
import VsMedal from './VsMedal';
// Utils
import { categoryLabel, placeWords, valueWords } from '@/utils/vs/vsWords';
import { vsCategoryIcon } from '@/utils/vs/vsIcons';

// A category's name with its icon on a small gold rubber stamp (21 Dec 2026, the user's wish: "now
// this page need style updates"), as a ticket's parts are headed
function CategoryHeading({ category, centred = false }) {
  const Icon = vsCategoryIcon(category);
  return (
    <h3
      id={`vs-${category}`}
      className={`grid grid-cols-[auto_auto] items-center gap-2.5 text-sm font-bold uppercase tracking-xl ${centred ? 'justify-center' : 'justify-start'}`}
    >
      <span aria-hidden='true' className='grid size-9 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-sm text-atlas-gold'>
        <Icon />
      </span>
      <span>{categoryLabel(category)}</span>
    </h3>
  );
}

// Each side's colour on the bars: the site's burgundy and its gold
const SIDES = ['bg-(--atlas-red-top)', 'bg-(--atlas-gold)'];

// Two people: each category as a head-to-head, a bar each for their share of the two numbers, on one
// ticket: the two names facing each other over a "Vs" stamp, each with their colour on the bars
function HeadToHead({ categories, pair }) {
  const [left, right] = pair;
  const who = (member) => (member.isYou ? `${member.name} (you)` : member.name);
  return (
    <div className='stub-ticket grid gap-6 px-5 py-6 sm:px-8' data-vs-head-to-head=''>
      <p className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3 text-base font-bold sm:text-lg'>
        <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 break-words'>
          <span aria-hidden='true' className={`size-3 rounded-full ${SIDES[0]}`} />
          <span>{who(left)}</span>
        </span>
        <span
          aria-hidden='true'
          className='grid size-12 -rotate-6 place-items-center rounded-full border-4 border-double border-atlas-gold text-sm font-bold uppercase tracking-wider text-atlas-gold'
          data-vs-stamp-versus=''
        >
          Vs
        </span>
        <span className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 break-words text-right'>
          <span>{who(right)}</span>
          <span aria-hidden='true' className={`size-3 rounded-full ${SIDES[1]}`} />
        </span>
      </p>
      <div className='grid gap-x-10 border-t border-dashed border-atlas-gold-muted md:grid-cols-2'>
        {categories.map((category) => {
          const a = left.values[category] ?? 0;
          const b = right.values[category] ?? 0;
          const share = a + b ? Math.round((a / (a + b)) * 100) : 50;
          return (
            <section key={category} aria-labelledby={`vs-${category}`} className='grid gap-2 border-b border-dashed border-atlas-gold-muted/60 py-4' data-vs-category={category}>
              <CategoryHeading category={category} centred />
              <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3'>
                <span className='grid grid-flow-col items-center gap-1.5 text-lg font-bold tabular-nums'>
                  <VsMedal medal={left.medals[category]} className='h-6 w-6' />
                  {valueWords(category, a)}
                </span>
                <span
                  aria-hidden='true'
                  className='grid h-3 overflow-hidden rounded-full border border-atlas-gold-muted'
                  style={{ gridTemplateColumns: `${share}fr ${100 - share}fr` }}
                >
                  <span className={SIDES[0]} />
                  <span className={SIDES[1]} />
                </span>
                <span className='grid grid-flow-col items-center gap-1.5 text-lg font-bold tabular-nums'>
                  {valueWords(category, b)}
                  <VsMedal medal={right.medals[category]} className='h-6 w-6' />
                </span>
              </div>
            </section>
          );
        })}
      </div>
    </div>
  );
}

// Three or more: each category a ticket of its own, everyone counted in their order, medals for
// the first three, your row in bold
function Ranked({ categories, members }) {
  return (
    <div className='grid gap-2.5 md:grid-cols-2'>
      {categories.map((category) => {
        const values = members.map((m) => m.values[category] ?? 0);
        const ranked = members
          .map((member, i) => ({ member, value: values[i], place: 1 + values.filter((v) => v > values[i]).length }))
          .sort((x, y) => x.place - y.place || x.member.name.localeCompare(y.member.name));
        return (
          <section key={category} aria-labelledby={`vs-${category}`} className='stub-ticket grid content-start gap-3 px-5 py-5 sm:px-6' data-vs-category={category}>
            <CategoryHeading category={category} />
            <ol className='grid border-t border-dashed border-atlas-gold-muted text-sm'>
              {ranked.map(({ member, value, place }) => (
                <li
                  key={member.key ?? member.name}
                  className={`grid grid-cols-[2.25rem_minmax(0,1fr)_auto_1.75rem] items-center gap-2 border-b border-dashed border-atlas-gold-muted/50 py-2 last:border-b-0 ${member.isYou ? 'font-bold' : ''}`}
                >
                  <span className='text-2xs font-bold uppercase tracking-wider text-atlas-gold'>{placeWords(place)}</span>
                  <span className='break-words'>
                    {member.name}
                    {member.isYou ? ' (you)' : ''}
                  </span>
                  <span className='text-base font-bold tabular-nums'>{valueWords(category, value)}</span>
                  <VsMedal medal={member.medals[category]} className='h-6 w-6' />
                </li>
              ))}
            </ol>
          </section>
        );
      })}
    </div>
  );
}

/**
 * Everything compared (26 Nov 2026; docs/API.md "Vs mode"), counting only the people with a map
 * that counts: two of them side by side, head to head; more, each category ranked with its
 * medals. One person alone sees their own numbers and an invitation to bring friends.
 */
function VsCategories({ categories, members }) {
  const counted = members.filter((m) => m.counting && m.values);
  if (counted.length === 2) return <HeadToHead categories={categories} pair={counted} />;
  return <Ranked categories={categories} members={counted} />;
}

export default VsCategories;
