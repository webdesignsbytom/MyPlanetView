import React from 'react';
// Components
import InviteLink from '@/components/plans/InviteLink';
import { AccountFacts, PARTS } from './accountParts';
import { REFUND_DAYS } from '@/utils/plans/billing';
// Hooks
import useReferral from '@/hooks/useReferral';

const count = (n) => Number(n ?? 0).toLocaleString('en-GB');

/**
 * Give a month, get a month (docs/API.md "Give a month, get a month"; 21 Nov 2026, the user's
 * wish): the member's own invite link (their code on the sign-up page, made the first time
 * they ask: a verified address), to copy or send (the share dialog; components/plans/InviteLink,
 * which Settings' "A free month from you" shows too). A friend who signs up with it gets their
 * first month free; once the friend pays, the member gets a month too (off their next bill if
 * they pay by card, else a month of Business), up to `perYear` a year. Then what it has
 * brought so far, as a boarding pass's fields under a dashed line (20 Dec 2026, the account page
 * in the site's style).
 */
function AccountReferralSection() {
  const invite = useReferral();
  const { referral, link } = invite;
  const perYear = referral?.perYear ?? 12;
  return (
    <div className={PARTS}>
      <div className='grid gap-4'>
        <p className='text-sm'>
          Invite a friend and you both get a free month. They get their first month of Business or First Class free; when they go on to
          pay and their {REFUND_DAYS} days to change their mind are over, you get a month too: off your next bill if you pay by card, or a month of Business if you don’t. Up to {perYear} months a year.
        </p>
        <InviteLink invite={invite} />
      </div>

      {link ? (
        <AccountFacts
          data-referral-counts=''
          facts={[
            { key: 'joined', term: 'Friends joined', value: count(referral.friendsJoined) },
            { key: 'paid', term: 'Went on to pay', value: count(referral.friendsPaid) },
            { key: 'earned', term: 'Free months earned', value: count(referral.monthsEarned) },
            // Friends still in their first payment's 14 days (28 Dec 2026): their months come after
            ...(referral.monthsWaiting > 0 ? [{ key: 'waiting', term: 'On their way', value: count(referral.monthsWaiting) }] : []),
            { key: 'left', term: 'Still to earn this year', value: count(referral.monthsLeftThisYear) },
          ]}
        />
      ) : null}
    </div>
  );
}

export default AccountReferralSection;
