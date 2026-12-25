import React, { useState } from 'react';
// Icons
import { FiMail } from 'react-icons/fi';
// Components
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import Button from '@/components/common/Button';
// Utils
import { SHARE_ROLE_OPTIONS } from '@/utils/sharing/shareRoles';
import { tidyEmail } from '@/utils/functions/email';

// "Add people": an email and a role. Someone with an account gets access straight away;
// anyone else is emailed an invite. On a map, `roleOptions` adds Co-owner, and `coOwner`
// (`{ options, room }`, utils/sharing/shareRoles.js coOwnerChoices) the travellers a co-owner
// could be: choosing Co-owner asks which one (19 Nov 2026). Re-adding someone already on the
// map as a co-owner is how an editor or viewer becomes one. Since 21 Dec 2026 (the user's pick: the
// design lab's boarding pass) an envelope in the address's field, and "Invite".
function ShareAddPersonForm({ onAdd, roleOptions = SHARE_ROLE_OPTIONS, coOwner = null }) {
  const [email, setEmail] = useState('');
  const [role, setRole] = useState('VIEWER');
  const [travellerId, setTravellerId] = useState('');
  const [busy, setBusy] = useState(false);

  const asCoOwner = role === 'CO_OWNER';
  const coOwnerOptions = coOwner?.options || [];
  const noRoom = asCoOwner && (!coOwner?.room || !coOwnerOptions.length);
  // The first free traveller until one is chosen
  const chosenTraveller = coOwnerOptions.some((o) => o.value === travellerId) ? travellerId : coOwnerOptions[0]?.value || '';

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email.trim() || noRoom) return;
    setBusy(true);
    try {
      await onAdd({ email: tidyEmail(email), role, ...(asCoOwner ? { travellerId: chosenTraveller } : {}) });
      setEmail('');
    } catch {
      // The dialog shows the message
    } finally {
      setBusy(false);
    }
  };

  return (
    // The row's items stretch, so the field, the dropdown and the button are all one height; the
    // dropdown as wide as the "People with access" rows' (ACCESS_ROW_CLASS)
    <form onSubmit={handleSubmit} className='grid gap-2 sm:grid-cols-[minmax(0,1fr)_8.5rem_auto]' noValidate>
      <label htmlFor='share-email' className='sr-only'>
        Email address
      </label>
      <span className='relative grid'>
        <FiMail aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' />
        <TextInput
          id='share-email'
          type='email'
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder='Their email address'
          autoComplete='off'
          inputMode='email'
          className='pl-10!'
        />
      </span>
      <PlainOptionSelect id='share-role' value={role} onChange={(e) => setRole(e.target.value)} options={roleOptions} ariaLabel='Role' />
      <Button type='submit' busy={busy} disabled={!email.trim() || noRoom}>
        Invite
      </Button>
      {asCoOwner ? (
        <div className='grid gap-1 text-sm sm:col-span-3'>
          {noRoom ? (
            <p role='status'>
              A co-owner is one of the map’s travellers with their own login, and every traveller here has one, or the
              map has no room for another. Add a traveller in Settings first.
            </p>
          ) : (
            <>
              <label htmlFor='share-traveller' className='font-medium'>
                Which traveller is this?
              </label>
              <PlainOptionSelect
                id='share-traveller'
                value={chosenTraveller}
                onChange={(e) => setTravellerId(e.target.value)}
                options={coOwnerOptions}
                ariaLabel='Which traveller is this?'
              />
              <p className='text-xs opacity-80'>
                A co-owner can change everything on this map, its settings and who it’s shared with, but can’t delete it.
              </p>
            </>
          )}
        </div>
      ) : null}
    </form>
  );
}

export default ShareAddPersonForm;
