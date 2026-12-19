import React, { useRef, useState } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Components
import ChangeEmailForm from '@/components/forms/ChangeEmailForm';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import { AccountAlert, AccountFacts, AccountPart, BUTTON_SIZE, PARTS, PART_NOTE, StatusStamp } from './accountParts';

/**
 * The account's email (20 Dec 2026, the account page in the site's style): the address and whether
 * it's verified as a boarding pass's fields, the status a small rubber stamp; an unverified one can
 * send its link again. Then, under a dashed line, a new address (ChangeEmailForm).
 */
function AccountEmailSection() {
  const { user, resendVerificationEmail } = useAuth();
  const verified = Boolean(user?.emailVerified);

  const [sending, setSending] = useState(false);
  const [alert, setAlert] = useState({ message: '', variant: 'error' });
  const alertRef = useRef(null);

  const onResend = async () => {
    setSending(true);
    const result = await resendVerificationEmail();
    setSending(false);
    setAlert(
      result.ok
        ? { message: `Verification email sent to ${user.email}.`, variant: 'success' }
        : { message: result.error, variant: 'error' },
    );
    requestAnimationFrame(() => alertRef.current?.focus());
  };

  return (
    <div className={PARTS}>
      <div className='grid gap-4' data-email-now=''>
        <AccountFacts
          facts={[
            { key: 'current', term: 'Current email', value: user?.email },
            {
              key: 'status',
              term: 'Status',
              value: (
                <StatusStamp good={verified} data-email-status={verified ? 'verified' : 'unverified'}>
                  {verified ? 'Verified' : 'Not verified'}
                </StatusStamp>
              ),
            },
          ]}
        />
        {verified ? (
          <p className={PART_NOTE}>Your email address is verified.</p>
        ) : (
          <div className='grid justify-items-start gap-3'>
            <p className='text-sm'>Your email address isn&apos;t verified yet. Check your inbox for the link, or send a new one.</p>
            <button type='button' className={`btn-poster ${BUTTON_SIZE}`} onClick={onResend} disabled={sending}>
              {sending ? <LoadingSpinner xs /> : 'Resend verification email'}
            </button>
            <AccountAlert innerRef={alertRef} message={alert.message} variant={alert.variant} />
          </div>
        )}
      </div>

      <AccountPart title='Change your email' headingId='change-email-heading'>
        <ChangeEmailForm />
      </AccountPart>
    </div>
  );
}

export default AccountEmailSection;
