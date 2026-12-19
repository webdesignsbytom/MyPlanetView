import React from 'react';
// Utils
import { topicPillClass } from '@/utils/layout/topicPills';
import { ACCOUNT_SECTIONS, accountGroups, sectionId } from '@/utils/account/accountSections';
// Hooks
import { goToAccountSection } from '@/hooks/useAccountSection';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import { TopicPillParts, TopicsHeading } from '@/components/common/TopicNav';
import { ACCOUNT_ICONS } from './accountIcons';
// Styles: the FAQ's card and topic pills
import '@/styles/faq.css';

const go = (id) => (event) => {
  event.preventDefault();
  goToAccountSection(id);
};

/**
 * The account page's index (19 Dec 2026, the user's wish: the page in the site's style, "but we
 * dont want to go over the top cos its more of a data page"; the same day, "make the account page
 * selector the style of this one from faq page"): from lg the FAQ's "Browse topics" card down the
 * side, staying in view as the page scrolls (components/common/TopicNav.jsx: a compass between
 * gold lines over "Account sections", each group's name in gold capitals over its sections, each a
 * cream pill with its icon in a ring, its name and an arrow, taking you to its card; the one being
 * read (`current`) burgundy with a gold edge). Its pills are the small ones, so all twelve fit on a
 * laptop's screen. Delete account's bin is red but on the burgundy. Below lg the site's dropdown,
 * "Go to", showing the one being read.
 */
function AccountSectionNav({ current }) {
  return (
    <>
      <nav
        aria-labelledby='account-nav-title'
        className='faq-card hidden content-start gap-3 px-3 py-4 lg:sticky lg:top-6 lg:grid'
        data-account-nav=''
      >
        <TopicsHeading id='account-nav-title'>Account sections</TopicsHeading>
        {accountGroups().map((group) => (
          <div key={group.id} className='grid gap-1.5' data-account-nav-group={group.id}>
            <p className='px-2 text-2xs uppercase tracking-xl text-atlas-gold'>{group.label}</p>
            <ul className='grid gap-1'>
              {group.sections.map((section) => {
                const Icon = ACCOUNT_ICONS[section.id];
                const on = section.id === current;
                return (
                  <li key={section.id} className='grid'>
                    <a
                      href={`#${sectionId(section.id)}`}
                      onClick={go(section.id)}
                      aria-current={on ? 'true' : undefined}
                      data-account-nav-item={section.id}
                      className={topicPillClass('small')}
                    >
                      <TopicPillParts size='small' icon={<Icon aria-hidden='true' className={section.danger && !on ? 'text-(--danger-red)' : undefined} />}>
                        {section.title}
                      </TopicPillParts>
                    </a>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>
      <label className='grid gap-1.5 text-sm font-semibold text-ground-ink lg:hidden' data-account-go-to=''>
        Go to
        <PlainOptionSelect
          value={current || ACCOUNT_SECTIONS[0].id}
          onChange={(event) => goToAccountSection(event.target.value)}
          options={ACCOUNT_SECTIONS.map((section) => ({ value: section.id, label: section.title }))}
        />
      </label>
    </>
  );
}

export default AccountSectionNav;
