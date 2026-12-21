import React from 'react';
// Components
import ShareMapPicture from './ShareMapPicture';
// Styles
import '@/styles/stubTicket.css';

// Small spaced capitals in gold, a ticket's printed labels
const LABEL = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';
// The facts' words a size down, labels less spaced (21 Dec 2026, the user's wish: "reduce the text
// size of everything in here"), so each fits its box on one line on a phone
const FACT_LABEL = 'text-[0.6rem] font-bold uppercase tracking-wider text-atlas-gold';
const FACT_VALUE = 'truncate text-sm leading-tight text-atlas-cream sm:text-base';
// The perforation's punched ends, showing the dialog's own colour
const NOTCH = 'stub-ticket-notch absolute z-10 size-5 rounded-full';

/**
 * The top of the share dialog, as a boarding pass (21 Dec 2026, the user's pick from the design
 * lab: "easy use option 2 anywhere we have the share modal like that"; until then SharePreview, the
 * picture beside the name said a second time): "Boarding pass · Sharing" and a barcode (from sm:
 * on a phone it squeezed the label onto two lines), then `children` (who can open it, or your role
 * on it), then `facts` as a boarding pass's fields in dashed boxes (`{ key, label, value }`: your
 * role, the people, the places); the picture of what's
 * shared (`picture`: `{ codes, pins }`, ShareMapPicture) on the stub, behind a dashed perforation
 * punched at both ends, on the right, across the top on a phone. With no picture, no stub.
 * `placeholder`: the picture's room alone (ShareLoading's unseen layout).
 */
function SharePass({ picture = null, placeholder = false, facts = [], children }) {
  return (
    <div
      data-share-pass=''
      className={`stub-ticket relative grid overflow-hidden ${picture ? 'sm:grid-cols-[minmax(0,1fr)_13rem]' : ''}`}
    >
      <div className='grid content-start gap-4 p-5'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
          <p className={LABEL}>Boarding pass · Sharing</p>
          <span aria-hidden='true' className='atlas-barcode hidden h-5 w-16 sm:block' />
        </div>
        {children}
        {facts.length ? (
          <dl className='grid gap-2' style={{ gridTemplateColumns: `repeat(${facts.length}, minmax(0, 1fr))` }} data-share-facts=''>
            {facts.map(({ key, label, value }) => (
              <div key={key} className='grid content-start gap-0.5 rounded-lg border border-dashed border-atlas-gold-muted/70 px-2.5 py-1.5' data-share-fact={key}>
                <dt className={FACT_LABEL}>{label}</dt>
                <dd className={FACT_VALUE}>{value}</dd>
              </div>
            ))}
          </dl>
        ) : null}
      </div>
      {picture ? (
        // The stub: first, across the top on a phone (the perforation along its foot); on the right from sm
        <div
          className='stub-ticket-stub relative row-start-1 grid content-center justify-items-center gap-2 border-b-2 border-dashed p-4 sm:col-start-2 sm:border-b-0 sm:border-l-2'
          data-share-stub=''
        >
          <span aria-hidden='true' className={`${NOTCH} -bottom-2.5 -left-2.5 sm:bottom-auto sm:-top-2.5`} />
          <span aria-hidden='true' className={`${NOTCH} -bottom-2.5 -right-2.5 sm:right-auto sm:-left-2.5`} />
          <div className='grid w-full max-w-64'>
            {placeholder ? <div className='aspect-[50/21]' /> : <ShareMapPicture codes={picture.codes} pins={picture.pins} />}
          </div>
          <p aria-hidden='true' className={`${LABEL} text-center`}>
            Destination: the world
          </p>
        </div>
      ) : null}
    </div>
  );
}

export default SharePass;
