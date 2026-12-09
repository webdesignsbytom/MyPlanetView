import React, { useState } from 'react';
// Api
import { cancelBounty } from '@/api/creatorPayoutsApi';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { money } from '@/utils/admin/creatorPayouts';

// Cancelling a held bounty (paid with the same card as another follower's) for good: the creator
// is never paid for that follower. `onCancelled(bounty)` once it's done.
function CancelBountyDialog({ bounty, code, onCancelled, onClose }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const confirm = async () => {
    setBusy(true);
    setError(null);
    try {
      await cancelBounty(bounty.id);
      onCancelled(bounty);
    } catch (err) {
      setError(err.friendlyMessage || 'It couldn’t be cancelled.');
      setBusy(false);
    }
  };

  return (
    <Modal title={`Cancel ${money(bounty.amountCents, bounty.currency)} for ${bounty.follower || 'this follower'}?`} onClose={onClose}>
      <p className='text-sm'>
        {code} will never be paid for this follower. It can’t be undone: pay it instead if the same card is a family’s, not the creator’s.
      </p>
      <InlineAlert>{error}</InlineAlert>
      <div className='grid grid-row justify-end gap-2'>
        <Button quiet onClick={onClose}>
          Keep it held
        </Button>
        <Button danger busy={busy} onClick={confirm}>
          Cancel it
        </Button>
      </div>
    </Modal>
  );
}

export default CancelBountyDialog;
