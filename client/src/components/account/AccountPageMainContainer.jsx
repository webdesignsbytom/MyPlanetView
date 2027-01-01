import React from 'react';
// Utils
import { ACCOUNT_SECTIONS, groupKicker } from '@/utils/account/accountSections';
// Components
import AccountCard from './AccountCard';
import AccountProfileSection from './AccountProfileSection';
import AccountGiftsSection from './AccountGiftsSection';
import AccountPostcardsSection from './AccountPostcardsSection';
import AccountReferralSection from './AccountReferralSection';
import AccountImportSection from './AccountImportSection';
import AccountEmailsSection from './AccountEmailsSection';
import AccountPlanSection from './AccountPlanSection';
import AccountEmailSection from './AccountEmailSection';
import AccountSessionsSection from './AccountSessionsSection';
import AccountTwoStepSection from './AccountTwoStepSection';
import AccountDataSection from './AccountDataSection';
import AccountDeleteSection from './AccountDeleteSection';
import ChangePasswordForm from '@/components/forms/ChangePasswordForm';

// What each section's card holds: the postcards sent from the map, each by its own link
// (docs/API.md "Postcards"); "Invite a friend", give a month, get a month (docs/API.md)
const BODIES = {
  profile: AccountProfileSection,
  email: AccountEmailSection,
  password: ChangePasswordForm,
  'two-step': AccountTwoStepSection,
  sessions: AccountSessionsSection,
  plan: AccountPlanSection,
  gifts: AccountGiftsSection,
  invite: AccountReferralSection,
  postcards: AccountPostcardsSection,
  import: AccountImportSection,
  emails: AccountEmailsSection,
  data: AccountDataSection,
  delete: AccountDeleteSection,
};

// The account page's cards, in the order and groups of utils/account/accountSections.js (19 Dec
// 2026: You, then Membership, Your travels and Privacy, as its index lists them)
function AccountPageMainContainer() {
  return (
    <div className='grid min-w-0 gap-6' data-account-cards=''>
      {ACCOUNT_SECTIONS.map((section) => {
        const Body = BODIES[section.id];
        return (
          <AccountCard
            key={section.id}
            id={section.id}
            title={section.title}
            kicker={groupKicker(section.group)}
            blurb={section.blurb}
            danger={section.danger}
          >
            <Body />
          </AccountCard>
        );
      })}
    </div>
  );
}

export default AccountPageMainContainer;
