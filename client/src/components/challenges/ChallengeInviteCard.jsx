import React, { useMemo, useState } from 'react';
// Api
import { resetChallengeLink } from '@/api/challengesApi';
import { useAuth } from '@/auth/AuthContext';
// Constants
import { challengeJoinPath } from '@/utils/constants/routes';
// Components
import PaperCard from '@/components/common/PaperCard';
import InlineAlert from '@/components/common/InlineAlert';
import ShareLinkBox from '@/components/common/ShareLinkBox';
// Utils
import { challengeShare, firstName } from '@/utils/sharing/shareLinks';
import { challengeName } from '@/utils/challenges/challengeWords';

// Inviting friends: the challenge's join link to copy, or send with the share dialog's message
// ("Charlie challenges you to …. Try and beat Charlie": 29 Nov 2026, the user's wish). Anyone
// with it can see the title, dates and who started it, and join once signed in. The
// starter can make a new link (`canReset`); the old one then stops working.
function ChallengeInviteCard({ challenge, canReset = false, onChanged }) {
  const { user } = useAuth();
  const link = useMemo(() => `${window.location.origin}${challengeJoinPath(challenge.joinCode)}`, [challenge.joinCode]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const full = challenge.members.length >= challenge.memberLimit;

  const reset = async () => {
    setBusy(true);
    setError(null);
    try {
      const { challenge: updated } = await resetChallengeLink(challenge.id);
      onChanged(updated);
      return true;
    } catch (err) {
      setError(err.friendlyMessage || 'A new link couldn’t be made.');
      return false;
    } finally {
      setBusy(false);
    }
  };

  return (
    <PaperCard strip title='Invite friends' titleId='challenge-invite-heading'>
      <p className='text-sm'>
        {full
          ? `This challenge has ${challenge.memberLimit} people, the most it can have.`
          : 'Send this link to the people you want to race. They sign in (or sign up), pick the map that counts for them, and they’re in. They’ll see names and counts, never your map or photos.'}
      </p>
      <ShareLinkBox
        {...challengeShare({ link, title: challengeName(challenge.title), sender: firstName(user?.name) })}
        reset={canReset ? { label: 'Make a new link', question: 'Make a new link? The old one stops working. Everyone already in stays in.', busy, onConfirm: reset } : null}
      />
      <InlineAlert>{error}</InlineAlert>
    </PaperCard>
  );
}

export default ChallengeInviteCard;
