import React, { useEffect, useMemo, useState } from 'react';
// Api
import { createReferral, getReferral } from '@/api/referralsApi';
// Components
import Button from '@/components/common/Button';
import ShareLinkBox from '@/components/common/ShareLinkBox';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import { AccountFacts, PARTS } from './accountParts';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Utils
import { inviteLinkFor } from '@/utils/plans/promoCodes';
import { referralShare } from '@/utils/sharing/shareLinks';

const count = (n) => Number(n ?? 0).toLocaleString('en-GB');

/**
 * Give a month, get a month (docs/API.md "Give a month, get a month"; 21 Nov 2026, the user's
 * wish): the member's own invite link (their code on the sign-up page, made the first time
 * they ask: a verified address), to copy or send (the share dialog). A friend who signs up with it gets their
 * first month free; once the friend pays, the member gets a month too (off their next bill if
 * they pay by card, else a month of Business), up to `perYear` a year. Then what it has
 * brought so far, as a boarding pass's fields under a dashed line (20 Dec 2026, the account page
 * in the site's style).
 */
function AccountReferralSection() {
  const mustVerify = useMustVerifyEmail();
  const [referral, setReferral] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    let alive = true;
    getReferral()
      .then(({ referral: loaded }) => alive && setReferral(loaded))
      .catch(() => alive && setError('Your invite couldn’t be loaded.'));
    return () => {
      alive = false;
    };
  }, []);

  const link = useMemo(() => (referral?.code ? inviteLinkFor(referral.code, window.location.origin) : null), [referral?.code]);

  const make = async () => {
    setBusy(true);
    setError(null);
    try {
      const { referral: made } = await createReferral();
      setReferral(made);
    } catch (err) {
      setError(err.friendlyMessage || 'Your link couldn’t be made. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  const perYear = referral?.perYear ?? 12;
  return (
    <div className={PARTS}>
      <div className='grid gap-4'>
        <p className='text-sm'>
          Invite a friend and you both get a free month. They get their first month of Business or First Class free; when they go on to
          pay, you get a month too: off your next bill if you pay by card, or a month of Business if you don’t. Up to {perYear} months a year.
        </p>

        {referral && !referral.code ? (
          mustVerify ? (
            <VerifyFirstNote action='get your invite link' />
          ) : (
            <div className='justify-self-start'>
              <Button small busy={busy} onClick={make}>
                Get my invite link
              </Button>
            </div>
          )
        ) : null}

        {link ? <ShareLinkBox {...referralShare({ link })} /> : null}

        {error ? (
          <p role='alert' className='text-sm font-medium text-status-critical'>
            {error}
          </p>
        ) : null}
      </div>

      {link ? (
        <AccountFacts
          data-referral-counts=''
          facts={[
            { key: 'joined', term: 'Friends joined', value: count(referral.friendsJoined) },
            { key: 'paid', term: 'Went on to pay', value: count(referral.friendsPaid) },
            { key: 'earned', term: 'Free months earned', value: count(referral.monthsEarned) },
            { key: 'left', term: 'Still to earn this year', value: count(referral.monthsLeftThisYear) },
          ]}
        />
      ) : null}
    </div>
  );
}

export default AccountReferralSection;
