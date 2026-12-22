import React, { useMemo, useState } from 'react';
// Icons
import { FiUserPlus } from 'react-icons/fi';
// Api
import { resetVsLink } from '@/api/vsApi';
import { useAuth } from '@/auth/AuthContext';
// Components
import TicketPartHeading from '@/components/common/TicketPartHeading';
import InlineAlert from '@/components/common/InlineAlert';
import ShareLinkBox from '@/components/common/ShareLinkBox';
// Utils
import { vsJoinLink } from '@/utils/vs/vsWords';
import { firstName, vsShare } from '@/utils/sharing/shareLinks';

/**
 * Bringing friends in (26 Nov 2026): the comparison's join link to copy or send (the share
 * dialog's message names the sender: "Charlie wants to compare travels with you"), how many are
 * in of the 8 it can have, and for the starter (`canReset`) a new link, the old one stopping.
 * A half of the comparison's ticket (VsDetail; 21 Dec 2026, the user's wish: "now this page need
 * style updates"), headed by its icon on a gold rubber stamp.
 */
function VsInviteCard({ group, canReset = false, onChanged }) {
  const { user } = useAuth();
  const link = useMemo(() => vsJoinLink(window.location.origin, group.joinCode), [group.joinCode]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const full = group.members.length >= group.memberLimit;

  const reset = async () => {
    setBusy(true);
    setError(null);
    try {
      const { group: updated } = await resetVsLink(group.id);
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
    <section aria-labelledby='vs-invite-heading' className='grid content-start gap-4 px-6 py-6 sm:px-8' data-vs-invite=''>
      <TicketPartHeading as='h2' id='vs-invite-heading' icon={<FiUserPlus />}>
        Bring your friends
      </TicketPartHeading>
      <p className='text-sm leading-relaxed' data-vs-count={group.members.length}>
        {full
          ? `${group.memberLimit} people are in, the most a comparison can have.`
          : `${group.members.length} of ${group.memberLimit} in. Send this link to the friends you want to compare with: they sign in, pick the map that counts for them, and they’re in. Everyone sees names and numbers, never a map or photos.`}
      </p>
      <ShareLinkBox
        {...vsShare({ link, title: group.title, sender: firstName(user?.name) })}
        reset={canReset ? { label: 'Make a new link', question: 'Make a new link? The old one stops working. Everyone already in stays in.', busy, onConfirm: reset } : null}
      />
      <InlineAlert>{error}</InlineAlert>
    </section>
  );
}

export default VsInviteCard;
