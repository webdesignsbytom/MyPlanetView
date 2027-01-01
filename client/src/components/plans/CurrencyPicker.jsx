import React, { useId } from 'react';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { CURRENCY_CHOICES } from '@/utils/plans/currency';

/**
 * Which currency the prices are in (docs/API.md "Prices in your currency"; HISTORY.md job 5): the
 * site's dropdown. An account already billed in one (Stripe keeps one currency per customer) gets
 * nothing: the prices are simply in its currency (19 Dec 2026, the user's wish: no line saying so on
 * the Pricing page). On the page's own ground, so its words use the ground's colours. Each choice
 * is its symbol alone (20 Dec 2026, the user's wish), so the box is only as wide as "A$" and its
 * arrow need.
 */
function CurrencyPicker({ currency, fixed = false, onPick, className = '' }) {
  const id = useId();

  if (fixed) return null;

  return (
    <div className={`grid grid-cols-[auto_6rem] items-center gap-3 ${className}`} data-currency-picker={currency}>
      <label htmlFor={id} className='text-sm font-semibold text-ground-ink'>
        Prices in
      </label>
      <PlainOptionSelect id={id} value={currency} onChange={(event) => onPick?.(event.target.value)} options={CURRENCY_CHOICES} />
    </div>
  );
}

export default CurrencyPicker;
