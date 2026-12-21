import React from 'react';

// A slider (21 Dec 2026, the user's wish: one look for every form on the site): the browser's
// own range control in the page's accent (the bright gold on a navy card, the navy on dark
// mode's cream), so every slider is the same. Anything else a range input takes (aria-label,
// aria-valuetext, data-* marks) goes straight on it.
function RangeInput({ id, value, onChange, min, max, step, disabled = false, className = '', ...rest }) {
  return (
    <input
      {...rest}
      id={id}
      type='range'
      value={value}
      onChange={onChange}
      min={min}
      max={max}
      step={step}
      disabled={disabled}
      className={`w-full cursor-pointer accent-colour6 disabled:cursor-not-allowed disabled:opacity-50 ${className}`}
    />
  );
}

export default RangeInput;
