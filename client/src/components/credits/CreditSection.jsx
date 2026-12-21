import React from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
import CreditRow from './CreditRow';

/**
 * One section of the credits page (the home page's photos, the landmarks'…): a card with where its
 * photos show, then each group (a country, a list) under its name, its photos' credits two or three
 * to a row on wider screens. A group off the screen isn't drawn until it's near (content-visibility),
 * as the landmarks alone are more than a thousand.
 */
function CreditSection({ section }) {
  const titleId = `credits-${section.id}-title`;
  return (
    <PaperCard strip title={section.title} titleId={titleId} id={`credits-${section.id}`} className='scroll-mt-6' data-credit-section={section.id}>
      <p className='text-atlas-muted'>{section.where}</p>
      {section.groups.map((group) => (
        <div
          key={group.id}
          className='grid gap-3 [contain-intrinsic-size:auto_20rem] [content-visibility:auto]'
          data-credit-group={group.id}
        >
          {group.title ? (
            <h3 id={`${group.id}-title`} className='text-lg font-semibold text-atlas-gold'>
              {group.title}
            </h3>
          ) : null}
          <ul className='grid gap-x-6 gap-y-4 sm:grid-cols-2 lg:grid-cols-3' aria-labelledby={group.title ? `${group.id}-title` : titleId}>
            {group.entries.map((item) => (
              <CreditRow key={item.id} item={item} />
            ))}
          </ul>
        </div>
      ))}
    </PaperCard>
  );
}

export default React.memo(CreditSection);
