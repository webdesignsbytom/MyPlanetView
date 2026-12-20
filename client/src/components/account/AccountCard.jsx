import React from 'react';
// Utils
import { sectionHeadingId, sectionId } from '@/utils/account/accountSections';
// Components
import PaperCard from '@/components/common/PaperCard';
import { ACCOUNT_ICONS } from './accountIcons';

/**
 * One section of the account page (utils/account/accountSections.js): the site's navy card (cream
 * in dark mode), headed as a country's ticket is (20 Dec 2026, the user's wish: "all the headers of
 * the sections should be a lighter blue like the others are"): on the lighter paper (`paper-aged`),
 * its icon in a gold ring, its group in small gold capitals (`kicker`) over its title in bold gold
 * capitals, a line under it saying what it's for (`blurb`, the card's description), and a gold rule
 * under the strip. `id` is the section's (its card `account-<id>`, its heading
 * `account-<id>-heading`, the index's targets); `danger` (deleting the account) rings its icon in
 * the delete button's red. A jump from the index leaves room above it.
 */
function AccountCard({ id, title, kicker = null, blurb = null, danger = false, children }) {
  const Icon = ACCOUNT_ICONS[id];
  const headingId = sectionHeadingId(id);
  const blurbId = blurb ? `${sectionId(id)}-blurb` : undefined;
  return (
    <PaperCard
      id={sectionId(id)}
      titleId={headingId}
      aria-labelledby={headingId}
      aria-describedby={blurbId}
      className={`scroll-mt-6 ${danger ? 'paper-danger' : ''}`}
      data-account-section={id}
      bodyClassName='gap-6'
      header={
        <header className='grid' data-account-card-header=''>
          <div className='paper-aged grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-4 px-6 py-4 sm:px-8' data-account-header-strip=''>
            <span
              aria-hidden='true'
              data-section-icon=''
              className={`grid size-11 place-items-center rounded-full border-[3px] border-double text-lg ${
                danger ? 'border-(--danger-red) text-(--danger-red)' : 'border-atlas-gold text-atlas-gold'
              }`}
            >
              {Icon ? <Icon /> : null}
            </span>
            <div className='grid min-w-0 gap-1'>
              {kicker ? (
                <p className='text-2xs uppercase tracking-xl text-atlas-gold' data-account-kicker=''>
                  {kicker}
                </p>
              ) : null}
              <h2
                id={headingId}
                tabIndex={-1}
                className='break-words text-2xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] focus:outline-none sm:text-[1.75rem]'
              >
                {title}
              </h2>
              {blurb ? (
                <p id={blurbId} className='pt-0.5 text-sm font-medium' data-account-blurb=''>
                  {blurb}
                </p>
              ) : null}
            </div>
          </div>
          <span aria-hidden='true' className='atlas-rule mx-6 h-px sm:mx-8' />
        </header>
      }
    >
      {children}
    </PaperCard>
  );
}

export default AccountCard;
