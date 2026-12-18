import React from 'react';

// A heading of the tick form (18 Dec 2026, the user's design): a gold outline icon, then the
// words in cream, larger than a field's usual label. A `<label>` for one field (`htmlFor`), or
// with `as='legend'` a group's name (a fieldset's legend; `as='span'` for a group named by
// aria-labelledby). `end` puts something on the row's far right (the photos' count).
const LOOK = 'grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-2.5 text-base text-atlas-cream sm:text-lg';

function TickLabel({ icon, children, htmlFor, id, as = 'label', required = false, end = null }) {
  const Tag = as;
  return (
    <Tag htmlFor={as === 'label' ? htmlFor : undefined} id={id} className={`${LOOK} ${as === 'legend' ? 'w-full pb-2' : ''}`}>
      <span aria-hidden='true' className='grid text-xl text-atlas-gold'>
        {icon}
      </span>
      <span>
        {children}
        {required ? (
          // The site's burgundy, as its main buttons (19 Dec 2026, the user's wish)
          <span aria-hidden='true' className='text-(--atlas-red-top)'>
            {' '}
            *
          </span>
        ) : null}
      </span>
      {end}
    </Tag>
  );
}

export default TickLabel;
