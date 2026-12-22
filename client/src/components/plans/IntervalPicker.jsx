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
// `look='buttons'` (the account page's plan, 20 Dec 2026, its sections in the site's style): the
// two as the site's choice buttons instead, the blue one and the chosen one burgundy, side by side
// at their own size, the legend in the account's part look. What a year saves goes in gold on a
// line of its own under the Yearly button, never inside it (21 Dec 2026, the user's wish), and
// describes its radio (`aria-describedby`), so a screen reader still hears it with the choice.
function IntervalPicker({ value, onChange, name, legend = 'How do you want to pay?', prices = null, currency, yearlyHint, disabled = false, look = 'cards' }) {
  const hints = { YEAR: capitalised(yearlyHint === undefined ? monthsFreeWords(prices) : yearlyHint) };
  if (look === 'buttons') {
    return (
      <fieldset className='grid min-w-0 gap-2' disabled={disabled} data-interval-picker='buttons'>
        <legend className='pb-2 text-sm font-medium'>{legend}</legend>
        <div className='grid grid-cols-2 items-start gap-2 sm:grid-cols-[repeat(2,minmax(0,12rem))]'>
          {CHOICES.map((choice) => {
            const chosen = value === choice.value;
            const hint = hints[choice.value];
            const hintId = hint ? `${name}-${choice.value.toLowerCase()}-hint` : undefined;
            return (
              <div key={choice.value} className='grid gap-1.5'>
                <label
                  data-interval-choice={choice.value}
                  className={`${chosen ? 'btn-poster' : 'btn-paper'} grid cursor-pointer content-center [--btn-leading:1.4rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.4rem] [--btn-size:1.05rem] has-[:disabled]:cursor-not-allowed has-[:disabled]:opacity-60 has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-offset-2 has-[:focus-visible:not([data-pointer-focus])]:outline-(--focus-ring)`}
                >
                  <input
                    type='radio'
                    name={name}
                    value={choice.value}
                    checked={chosen}
                    onChange={() => onChange(choice.value)}
                    aria-describedby={hintId}
                    className='sr-only'
                  />
                  <span>{choice.label}</span>
                </label>
                {hint ? (
                  <span id={hintId} className='text-center text-sm leading-tight text-atlas-gold' data-interval-hint={choice.value}>
                    {hint}
                  </span>
                ) : null}
              </div>
            );
          })}
        </div>
      </fieldset>
    );
  }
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
