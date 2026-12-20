import React from 'react';
import { Link } from 'react-router-dom';
// Components
import { PlusIcon } from '../bucketIcons';

// The buttons every design of the bucket list page's numbers card shares (16 Dec 2026, the
// user's wish: a few designs of it to pick from, on the design lab: cardOptionList.js); what they show
// is cardData.js

/** One way on (cardData.js `cardWays`): a link to the map (MapExperience reads `openPanel`), else a button. */
export function Way({ way, className, children }) {
  const data = way.data ? { [way.data]: '' } : {};
  if (way.to) {
    return (
      <Link to={way.to} state={way.state} className={className} {...data}>
        {children}
      </Link>
    );
  }
  return (
    <button type='button' className={className} onClick={way.onClick} {...data}>
      {children}
    </button>
  );
}

// The gold button: a pill like the ways on beside it, with a navy edge (20 Dec 2026, the user's
// wish: "round this yellow button like the others and give it a blue border")
export const GOLD_BUTTON =
  'grid grid-flow-col items-center justify-center gap-3 whitespace-nowrap rounded-full border-2 border-(--atlas-deep) bg-linear-to-b from-(--atlas-gold-bright) to-(--atlas-gold) px-6 py-3 text-lg font-bold leading-tight text-(--atlas-deep) shadow-[0_6px_16px_var(--atlas-shadow)] transition hover:brightness-110 active:scale-[0.98] motion-reduce:transition-none';

/** "Add an experience", for the map's editors (`onAdd`). */
export function AddButton({ onAdd, className = GOLD_BUTTON }) {
  if (!onAdd) return null;
  return (
    <button type='button' className={className} onClick={onAdd} data-bucket-add=''>
      <PlusIcon className='size-5 shrink-0' />
      Add an experience
    </button>
  );
}
