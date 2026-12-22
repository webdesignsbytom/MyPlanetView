import React from 'react';
// Components
import { ChecklistIcon, MapIcon, PhotoIcon, PlusIcon } from '@/components/bucketList/bucketIcons';

// Dev server only: a copy of the bucket list page's row of buttons under its numbers
// (components/bucketList/cardOptions/TicketsCard.jsx and cardParts.jsx, 21 Dec 2026), for the
// button colour lab. "Add an experience" is marked data-lab-main, so the lab's colours reach it
// too. Its buttons do nothing here.

const GOLD_BUTTON =
  'grid grid-flow-col items-center justify-center gap-3 whitespace-nowrap rounded-full border-2 border-(--atlas-deep) bg-linear-to-b from-(--atlas-gold-bright) to-(--atlas-gold) px-6 py-3 text-lg font-bold leading-tight text-(--atlas-deep) shadow-[0_6px_16px_var(--atlas-shadow)] transition hover:brightness-110 active:scale-[0.98] motion-reduce:transition-none';
const NAVY_PILL =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-full border border-(--atlas-gold-muted) bg-linear-to-b from-(--atlas-raised) to-(--atlas-deep) px-5 py-3 text-base leading-tight text-(--atlas-cream) shadow-[0_4px_12px_var(--atlas-shadow)] transition-colors hover:border-(--atlas-gold) hover:text-(--atlas-gold-bright) dark:text-(--atlas-gold)';
const NAVY_PILL_ICON = 'h-6 w-auto shrink-0 text-(--atlas-gold)';

const WAYS = [
  { key: 'map', label: 'View on map', Icon: MapIcon },
  { key: 'photos', label: 'My photos', Icon: PhotoIcon },
  { key: 'list', label: 'Manage list', Icon: ChecklistIcon },
];

function LabBucketButtons() {
  return (
    <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
      <button type='button' className={GOLD_BUTTON} data-lab-main=''>
        <PlusIcon className='size-5 shrink-0' />
        Add an experience
      </button>
      {WAYS.map((way) => (
        <button key={way.key} type='button' className={NAVY_PILL}>
          <way.Icon className={NAVY_PILL_ICON} />
          {way.label}
        </button>
      ))}
    </div>
  );
}

export default LabBucketButtons;
