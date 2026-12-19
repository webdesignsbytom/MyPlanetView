import React from 'react';
// Utils
import { sectionHeadingId, sectionId } from '@/utils/account/accountSections';
// Components
import PaperCard from '@/components/common/PaperCard';
import { ACCOUNT_ICONS } from './accountIcons';

/**
 * One section of the account page (utils/account/accountSections.js): the site's navy card, its
 * title in gold capitals beside its icon in a gold ring, over a gold rule (19 Dec 2026, the
 * user's wish: the account page in the site's style, "but we dont want to go over the top cos
 * its more of a data page"). `id` is the section's (its card `account-<id>`, its heading
 * `account-<id>-heading`, the index's targets); `danger` (deleting the account) rings its icon
 * in the delete button's red. A jump from the index leaves room above it.
 */
function AccountCard({ id, title, danger = false, children }) {
  const Icon = ACCOUNT_ICONS[id];
  const headingId = sectionHeadingId(id);
  return (
    <PaperCard
      id={sectionId(id)}
      titleId={headingId}
      aria-labelledby={headingId}
      className={`scroll-mt-6 ${danger ? 'paper-danger' : ''}`}
      data-account-section={id}
      header={
        <header className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-4 gap-y-4 px-6 pt-6 sm:px-8'>
          <span
            aria-hidden='true'
            data-section-icon=''
            className={`grid size-11 place-items-center rounded-full border-[3px] border-double text-lg ${
              danger ? 'border-(--danger-red) text-(--danger-red)' : 'border-atlas-gold text-atlas-gold'
            }`}
          >
            {Icon ? <Icon /> : null}
          </span>
          <h2 id={headingId} tabIndex={-1} className='text-2xl uppercase leading-tight tracking-wide text-atlas-title focus:outline-none sm:text-[1.75rem]'>
            {title}
          </h2>
          <span aria-hidden='true' className='atlas-rule col-span-2 h-px' />
        </header>
      }
    >
      {children}
    </PaperCard>
  );
}

export default AccountCard;
