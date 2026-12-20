import React from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';

/**
 * The account page's own parts (20 Dec 2026, the user's wish: its sections "lazily designed and
 * dont match much of our theme from other pages"), drawn as the site's tickets are, kept plain as
 * it's a page of data: a part's heading in gold with a quieter line under it (Settings' look), parts
 * parted by dashed gold lines, facts as a boarding pass's fields (a gold label in spaced capitals
 * over its value, on a dashed box), a row of words with its button on the right, and a status as a
 * small rubber stamp. Every colour is the atlas card's, so they follow light and dark mode.
 */

// Small spaced capitals, a ticket's printed labels
export const FACT_LABEL = 'text-2xs uppercase tracking-xl text-atlas-gold-muted';
// A part's heading, and the quieter line under it
export const PART_HEADING = 'text-xl leading-tight text-atlas-gold';
export const PART_NOTE = 'text-sm text-atlas-muted';
// Parts one under another, a dashed gold line between each two with room either side (whole class
// names, as Tailwind finds them in the source)
export const PARTS =
  'grid content-start gap-6 [&>*+*]:border-t [&>*+*]:border-dashed [&>*+*]:border-atlas-gold-muted/60 [&>*+*]:pt-6';
// A form's buttons: their own size, side by side from the start of the row
export const FORM_BUTTONS = 'grid justify-start gap-3 sm:grid-flow-col';
// A plain <button class='btn-poster|btn-paper|btn-danger'> at components/common/Button's `small`
// size, the size of every button on the account page (a page of data: the moment forms' size), for
// the few that need more than Button gives (the avatar's aria-disabled)
export const BUTTON_SIZE =
  'grid-row justify-center gap-2 [--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.25rem] [--btn-size:1rem] pointer-coarse:[--btn-pad-y:0.5rem]';

/**
 * A part of a card under its own heading (an h3), with a line under it. `id` names the heading
 * (`headingId`), so a part can be labelled by it.
 */
export function AccountPart({ title, note = null, headingId, children, className = '', ...rest }) {
  return (
    <div className={`grid min-w-0 content-start gap-4 ${className}`} {...rest}>
      <div className='grid gap-1'>
        <h3 id={headingId} className={PART_HEADING}>
          {title}
        </h3>
        {note ? <p className={PART_NOTE}>{note}</p> : null}
      </div>
      {children}
    </div>
  );
}

/**
 * Facts as a boarding pass's fields: each a dashed box, its name in gold spaced capitals over its
 * value. `facts` is [{ key, term, value }]; a fact without a value is left out.
 */
export function AccountFacts({ facts, className = '', ...rest }) {
  const shown = facts.filter((fact) => fact.value !== null && fact.value !== undefined && fact.value !== '');
  if (!shown.length) return null;
  return (
    <dl className={`grid gap-3 sm:grid-cols-[repeat(auto-fit,minmax(11rem,1fr))] ${className}`} {...rest}>
      {shown.map(({ key, term, value, valueProps = {} }) => (
        <div key={key} className='grid content-start gap-1 rounded-lg border border-dashed border-atlas-gold-muted/70 bg-atlas-raised/60 px-4 py-3' data-account-fact={key}>
          <dt className={FACT_LABEL}>{term}</dt>
          <dd className='break-words font-semibold leading-snug' {...valueProps}>
            {value}
          </dd>
        </div>
      ))}
    </dl>
  );
}

/**
 * A row: its heading and words on the left, its button (`action`) on the right; one under the
 * other on a phone. `id` marks it (`data-account-row`).
 */
export function AccountRow({ id, title, headingId, action, children }) {
  return (
    <div className='grid min-w-0 gap-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-center sm:gap-6' data-account-row={id}>
      <div className='grid min-w-0 gap-1'>
        <h3 id={headingId} className='text-lg leading-tight text-atlas-gold'>
          {title}
        </h3>
        <div className={`grid gap-1 ${PART_NOTE}`}>{children}</div>
      </div>
      {action ? <div className='grid justify-items-start sm:justify-items-end'>{action}</div> : null}
    </div>
  );
}

/**
 * What a form's last try came to, in a box on the card's left as its fields are (the forms'
 * FormAlert, centred under a centred form until 20 Dec 2026): announced, and focusable through
 * `innerRef` so a form can move focus to it. `variant` 'error' or 'success'; nothing without a
 * message.
 */
export function AccountAlert({ innerRef, message, variant = 'error' }) {
  if (!message) return null;
  const isError = variant === 'error';
  return (
    <p
      ref={innerRef}
      role='alert'
      aria-live={isError ? 'assertive' : 'polite'}
      aria-atomic='true'
      tabIndex={-1}
      className={`rounded-lg border px-3 py-2 text-sm ${isError ? 'tone-danger' : 'tone-good'}`}
      data-account-alert={isError ? 'error' : 'success'}
    >
      {message}
    </p>
  );
}

/**
 * A status as a small rubber stamp pressed on the card, tilted: `good` in the green ink with a
 * tick ("Verified"), else in gold ("Not verified"). Its words are read as they are.
 */
export function StatusStamp({ good = false, children, ...rest }) {
  return (
    <span
      className={`inline-grid -rotate-3 grid-flow-col items-center gap-1.5 justify-self-start rounded-md border-[3px] border-double px-2.5 py-0.5 text-xs font-bold uppercase leading-tight tracking-widest ${
        good ? 'border-status-good text-status-good' : 'border-atlas-gold text-atlas-gold'
      }`}
      {...rest}
    >
      {good ? <FaCheck aria-hidden='true' className='text-[0.65rem]' /> : null}
      {children}
    </span>
  );
}
