import React from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
import CreditRow from './CreditRow';

/**
 * One section of the credits page (the home page's photos, the landmarks'…): a card with where its
 * photos show, then each group (a country, a list) under its name, its photos' credits as tiles,
 * as many to a row as fit at 17rem or more (one on a phone). A group off the screen isn't drawn until it's near (content-visibility),
 * as a search can find hundreds. `title` and `where` say otherwise where the page's title already
 * names the section (its own page: the count of its photos, and no `where`).
 */
function CreditSection({ section, title = section.title, where = section.where }) {
  const titleId = `credits-${section.id}-title`;
  return (
    <PaperCard
      strip
      title={title}
      titleId={titleId}
      id={`credits-${section.id}`}
      className='scroll-mt-6'
      bodyClassName='gap-6'
      data-credit-section={section.id}
    >
      {where ? <p className='text-atlas-muted'>{where}</p> : null}
      {section.groups.map((group) => (
        <div
          key={group.id}
          className='grid gap-4 [contain-intrinsic-size:auto_24rem] [content-visibility:auto]'
          data-credit-group={group.id}
        >
          {group.title ? (
            <h3 id={`${group.id}-title`} className='text-xl font-semibold text-atlas-gold'>
              {group.title}
            </h3>
          ) : null}
          <ul
            className='grid grid-cols-[repeat(auto-fill,minmax(min(100%,17rem),1fr))] gap-5'
            data-credit-tiles=''
            aria-labelledby={group.title ? `${group.id}-title` : titleId}>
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
