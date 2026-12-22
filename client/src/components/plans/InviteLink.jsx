import React from 'react';
// Components
import Button from '@/components/common/Button';
import ShareLinkBox from '@/components/common/ShareLinkBox';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
// Hooks
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
// Utils
import { referralShare } from '@/utils/sharing/shareLinks';

/**
 * The member's own invite link ("Give a month, get a month"), for the account page's "Invite a
 * friend" and Settings' "A free month from you" (21 Dec 2026, the user's wish: a link to give out
 * from Settings too): `invite` is useReferral's. "Get my invite link" while they have no code (a
 * verified address, else why not), then the link to copy or send (the share dialog), and what
 * went wrong. Nothing while the invite loads.
 */
function InviteLink({ invite }) {
  const mustVerify = useMustVerifyEmail();
  const { referral, link, busy, error, make } = invite;
  if (!referral && !error) return null;
  return (
    <div className='grid gap-3' data-invite-link-part=''>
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
  );
}

export default InviteLink;
