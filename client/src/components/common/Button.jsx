import React from 'react';

// Button sizes, through btn-poster / btn-paper's variables. `small` is for actions
// inside a list (a trip stop's Edit and Remove); on touch screens it keeps a 40px target.
const SIZE_DEFAULT = '[--btn-leading:1.5rem] [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] [--btn-size:1.125rem]';
const SIZE_SMALL = '[--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] pointer-coarse:[--btn-pad-y:0.5rem]';

// A form or dialog button, in the site's travel-paperwork style: poster red with a brown
// edge (btn-poster); `quiet` is the parchment one (btn-paper); `danger` is a delete
// button's red with white lettering (btn-danger), for removing things. `ariaLabel` names it when the visible
// word alone is ambiguous (one "Edit" per list item); `ref` reaches the <button>.
// `ariaExpanded` for a button that shows and hides something below it, `ariaControls` naming it.
// `className` adds to its own. On an atlas page all three kinds draw their lettering a tenth
// under --btn-size, so a burgundy, a navy and a red button of one size are one size.
// `form` names the form a submit button outside it sends (the trip planner's, past its stops).
function Button({
  children,
  onClick,
  type = 'button',
  disabled = false,
  busy = false,
  quiet = false,
  danger = false,
  small = false,
  ariaLabel,
  ariaExpanded,
  ariaControls,
  className = '',
  form,
  ref,
}) {
  return (
    <button
      ref={ref}
      type={type}
      form={form}
      onClick={onClick}
      disabled={disabled || busy}
      aria-busy={busy ? 'true' : undefined}
      aria-label={ariaLabel}
      aria-expanded={ariaExpanded}
      aria-controls={ariaControls}
      className={`grid-row justify-center gap-2 ${small ? SIZE_SMALL : SIZE_DEFAULT} ${
        danger ? 'btn-danger' : quiet ? 'btn-paper' : 'btn-poster'
      }${className ? ` ${className}` : ''}`}
    >
      {children}
    </button>
  );
}

export default Button;
