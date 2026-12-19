import React from 'react';
// Utils
import { monthsFreeWords, priceText, yearlyMonthText } from '@/utils/plans/billing';

// Yearly first (19 Dec 2026, the user's wish: the yearly price first, as a monthly figure)
const CHOICES = [
  { value: 'YEAR', label: 'Yearly' },
  { value: 'MONTH', label: 'Monthly' },
];

const capitalised = (words) => (words ? words[0].toUpperCase() + words.slice(1) : null);

// Paying yearly or monthly, as two ticket-style radio cards (like the map's group picker),
// yearly first. `prices` ({ MONTH, YEAR } in `currency`'s smallest unit) puts each price on its
// card, the yearly one as its month ("£3.25 a month, paid yearly") over the year's total.
// The yearly card says what a year saves ("About four months free"): `yearlyHint`'s words, else
// worked out from `prices`.
function IntervalPicker({ value, onChange, name, legend = 'How do you want to pay?', prices = null, currency, yearlyHint, disabled = false }) {
  const hints = { YEAR: capitalised(yearlyHint === undefined ? monthsFreeWords(prices) : yearlyHint) };
  return (
    // min-w-0: a fieldset is never narrower than its content otherwise, which widened the
    // whole card on a phone
    <fieldset className='grid min-w-0 gap-2' disabled={disabled}>
      <legend className='text-sm font-medium'>{legend}</legend>
      <div className='grid grid-cols-2 gap-2'>
        {CHOICES.map((choice) => (
          <label
            key={choice.value}
            className={`grid cursor-pointer gap-0.5 border-2 px-3 py-2 transition has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-colour6 has-[:disabled]:cursor-not-allowed has-[:disabled]:opacity-60 ${
              value === choice.value
                ? 'paper-aged border-poster-red text-poster-ink shadow-paper'
                : 'border-dashed border-poster-brown/60 hover:border-solid hover:border-poster-brown'
            }`}
          >
            <input
              type='radio'
              name={name}
              value={choice.value}
              checked={value === choice.value}
              onChange={() => onChange(choice.value)}
              className='sr-only'
            />
            <span className='font-travel text-lg uppercase leading-tight tracking-wide'>{choice.label}</span>
            {prices ? (
              <span className='text-sm' data-interval-price={choice.value}>
                {choice.value === 'YEAR' ? yearlyMonthText(prices.YEAR, currency) : priceText(prices.MONTH, 'MONTH', currency)}
              </span>
            ) : null}
            {prices && choice.value === 'YEAR' ? <span className='text-xs'>{priceText(prices.YEAR, 'YEAR', currency)}</span> : null}
            {hints[choice.value] ? <span className='text-xs opacity-80'>{hints[choice.value]}</span> : null}
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export default IntervalPicker;
