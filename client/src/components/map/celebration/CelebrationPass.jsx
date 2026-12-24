import React from 'react';
// Components
import CloseStamp from '@/components/common/CloseStamp';
// Utils
import { factSpans } from '@/utils/map/celebrations';

// Small spaced capitals, a ticket's printed labels (less spaced on a phone, so "Boarding pass ·
// Arrived" keeps to one line beside the barcode and close stamp)
const LABEL = 'text-2xs uppercase tracking-xl text-atlas-gold-muted max-sm:tracking-wider';
// A punched notch where the tear line meets the ticket's edge, showing the dimmed page behind
const NOTCH = 'absolute z-10 size-5 rounded-full border border-atlas-gold-muted bg-photo-stage';

/**
 * The celebration's ticket as a boarding pass (22 Dec 2026, the user's pick from the design lab's
 * "The celebration's ticket", its second: "Boarding pass"; CelebrationDialog draws it for every
 * kind): `label` printed along its top ("Boarding pass · Arrived") with a barcode and the close
 * stamp, then `kicker` over the heading in gold capitals, the `facts` in dashed boxes two to a
 * row (`{ key, label, value, progress?, bar?, wide? }`: `progress` marks the line saying how far
 * along something is, `bar` a gold bar under it in per cent, `wide` the whole row), then behind
 * a dashed tear line punched at both ends a stub: `stamp` (the passport's stamp, a One Shot's,
 * the medal) coming down beside the `words` (the dialog's description) and the `buttons`.
 * `labelProps` marks the label (a One Shot's list). On a short phone held upright a little
 * tighter, and on a phone held sideways the facts are for screen readers alone, so the whole
 * ticket fits the screen's height. `className` adds to the ticket's own (a landing's slide in).
 */
function CelebrationPass({ label, labelProps = {}, kicker, heading, titleId, textId, words, facts = [], stamp = null, buttons, after = null, onClose, className = '' }) {
  const spans = factSpans(facts);
  return (
    <div
      className={`ticket-edge relative grid max-h-full w-full grid-rows-[minmax(0,1fr)] overflow-hidden rounded-xl bg-paper-cream text-colour4 shadow-paper outline-1 outline-offset-[-8px] outline-dashed outline-atlas-gold-muted/70 ${className}`}
      data-celebration-ticket=''
    >
      {/* Never scrolls (25 Nov 2026, the user's wish: "there should be no scrollbars on any of
          this"): the stamp waits to come down at 2.4× its size (stamp-slam), which gave a
          scrolling box a scrollbar each way as it opened. What passes the ticket's edge is cut
          off by the ticket (overflow-hidden), with no bar. */}
      <div className='grid min-h-0 content-start' data-celebration-body=''>
        <div className='grid gap-3 px-5 pb-5 pt-4 shortphone:gap-2.5 shortphone:pb-4 sideways:gap-2 sideways:pb-3 sideways:pt-3' data-celebration-pass=''>
          <div className='grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-3'>
            <p className={LABEL} data-celebration-label='' {...labelProps}>
              {label}
            </p>
            <span aria-hidden='true' className='atlas-barcode h-5 w-14' />
            <CloseStamp label='Close' onClick={onClose} small />
          </div>
          <div className='grid gap-1'>
            {kicker ? (
              <p className='text-sm font-semibold uppercase tracking-wider text-atlas-gold-muted' data-celebration-kicker=''>
                {kicker}
              </p>
            ) : null}
            <h2 id={titleId} className='break-words text-xl font-bold uppercase leading-tight tracking-wide text-atlas-title sideways:text-lg'>
              {heading}
            </h2>
          </div>
          {facts.length ? (
            <dl className='grid grid-cols-2 gap-2 sideways:sr-only' data-celebration-facts=''>
              {facts.map((fact, i) => (
                <div
                  key={fact.key}
                  className={`grid content-start gap-0.5 rounded-md border border-dashed border-atlas-gold-muted px-3 py-2 shortphone:py-1.5 ${spans[i] ? 'col-span-2' : ''}`}
                  data-celebration-fact={fact.key}
                  {...(fact.boxProps || {})}
                >
                  <dt className={LABEL}>{fact.label}</dt>
                  <dd className='text-sm font-semibold leading-snug' {...(fact.progress === undefined ? {} : { 'data-celebration-progress': fact.progress })}>
                    {fact.value}
                  </dd>
                  {fact.bar === undefined ? null : (
                    <span aria-hidden='true' className='mt-1 grid h-2.5 overflow-hidden rounded-full border border-atlas-gold-muted bg-atlas-deep/50' data-celebration-bar=''>
                      <span className='h-full rounded-full bg-atlas-gold' style={{ width: `${fact.bar}%` }} />
                    </span>
                  )}
                </div>
              ))}
            </dl>
          ) : null}
        </div>

        {/* The stub, behind a dashed tear line punched where it meets the edges */}
        <div
          className={`relative grid items-center gap-4 border-t border-dashed border-atlas-gold-muted px-5 pb-5 pt-5 shortphone:pb-4 shortphone:pt-4 sideways:pb-3 sideways:pt-3 ${
            stamp ? 'grid-cols-[7.5rem_minmax(0,1fr)] sideways:grid-cols-[6rem_minmax(0,1fr)]' : ''
          }`}
          data-celebration-stub=''
        >
          <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
          <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5`} />
          {stamp}
          <div className='grid content-center gap-3'>
            <p id={textId} className='text-sm'>
              {words}
            </p>
            <div className='grid gap-2' data-celebration-buttons=''>
              {buttons}
            </div>
            {after}
          </div>
        </div>
      </div>
    </div>
  );
}

export default CelebrationPass;
