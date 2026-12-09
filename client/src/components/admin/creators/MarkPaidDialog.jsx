import React, { useState } from 'react';
// Api
import { markBountiesPaid } from '@/api/creatorPayoutsApi';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
// Utils
import { money, payableBounties } from '@/utils/admin/creatorPayouts';

const NOTE_MAX = 200;

// "Mark paid": a creator's payable bounties, paid together by PayPal or Wise, recorded with the
// payment's reference. `onPaid(creator)` once the server has them as paid.
function MarkPaidDialog({ creator, onPaid, onClose }) {
  const due = payableBounties(creator);
  const total = money(
    due.reduce((sum, bounty) => sum + (bounty.amountCents || 0), 0),
    due[0]?.currency,
  );
  const [note, setNote] = useState('');
  const [noteError, setNoteError] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const submit = async (e) => {
    e.preventDefault();
    setError(null);
    const reference = note.trim();
    if (!reference) {
      setNoteError('Add the payment’s reference, so it can be found later.');
      return;
    }
    setBusy(true);
    try {
      await markBountiesPaid(
        due.map((bounty) => bounty.id),
        reference,
      );
      onPaid(creator);
    } catch (err) {
      setError(err.friendlyMessage || 'They couldn’t be marked paid.');
      setBusy(false);
    }
  };

  return (
    <Modal title={`Mark ${total} paid to ${creator.code}`} onClose={onClose}>
      <form className='grid gap-3' onSubmit={submit} noValidate>
        <p className='text-sm'>
          Send {creator.creator ? creator.creator.name : 'the creator'} {total} by PayPal or Wise first, for{' '}
          {due.length === 1 ? 'one follower' : `${due.length.toLocaleString('en-GB')} followers`}. Then note the payment here: these will show as
          paid, with its reference.
        </p>
        <FormField
          id='mark-paid-note'
          label='The payment’s reference'
          hint='The PayPal or Wise transaction ID, e.g. “PayPal 7XK2…”.'
          error={noteError}
          required
        >
          <TextInput
            value={note}
            maxLength={NOTE_MAX}
            autoComplete='off'
            spellCheck='false'
            onChange={(e) => {
              setNote(e.target.value);
              setNoteError(null);
            }}
          />
        </FormField>
        <InlineAlert>{error}</InlineAlert>
        <div className='grid grid-row justify-end gap-2'>
          <Button quiet onClick={onClose}>
            Cancel
          </Button>
          <Button type='submit' busy={busy}>
            Mark paid
          </Button>
        </div>
      </form>
    </Modal>
  );
}

export default MarkPaidDialog;
