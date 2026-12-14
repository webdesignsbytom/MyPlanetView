import React, { useEffect, useId, useState } from 'react';
// Api
import { deleteMap, transferMap } from '@/api/travelApi';
// Components
import MapActionButton from './MapActionButton';
import VerifyFirstNote from './VerifyFirstNote';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
// Utils
import { recall } from '@/utils/data/panelCache';
import { preloadSharing, sharingKey } from '@/utils/sharing/sharingCache';
import { DELETE_MAP_WORDS, coOwnersOf, deleteMapWords, typedDeleteWords } from '@/utils/map/mapBin';

// Deleting a map you own (not your default one): it goes in the bin for 30 days (docs/API.md
// "Deleting a map"; 14 Dec 2026, the user's wish), out of sight of everyone, for you to restore from
// Your maps; each co-owner is emailed and can keep it. With a co-owner, "Give it to Sam instead"
// comes first: the map becomes theirs at once and you leave it (the transfer, not staying on).
// `locked`: the email address isn't verified yet, so it says that instead.
// Deleting asks for the words DELETE MAP to be typed first, then "Confirm and delete" (14 Dec
// 2026, the user's wish: it was a "Yes, delete it" button; typedDeleteWords).

function DeleteMapSection({ map, locked = false, onDeleted }) {
  const typedId = useId();
  const key = sharingKey('map', map.id);
  const [sharing, setSharing] = useState(() => recall(key));
  // null, 'delete' or 'give'
  const [confirming, setConfirming] = useState(null);
  const [typed, setTyped] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    preloadSharing('map', map.id).then(() => {
      if (!cancelled) setSharing(recall(key));
    });
    return () => {
      cancelled = true;
    };
  }, [map.id, key]);

  const coOwners = coOwnersOf(sharing);
  const heir = coOwners[0] || null;

  const run = async (action, failure) => {
    setBusy(true);
    setError(null);
    try {
      await action();
      onDeleted();
    } catch (err) {
      setError(err.friendlyMessage || failure);
      setBusy(false);
    }
  };
  const handleDelete = () => run(() => deleteMap(map.id), 'The map could not be deleted.');
  const handleGive = () => run(() => transferMap(map.id, { userId: heir.userId, stayAsEditor: false }), 'The map could not be handed over.');

  return (
    <section
      className='grid gap-2 border-t-2 border-dashed border-poster-brown/50 pt-4'
      aria-labelledby='delete-map-heading'
      data-delete-map
    >
      <h3 id='delete-map-heading' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
        Delete this map
      </h3>
      {deleteMapWords(
        map.name,
        coOwners.map((m) => m.name),
      ).map((line) => (
        <p key={line} className='text-sm opacity-80'>
          {line}
        </p>
      ))}
      {locked ? (
        <VerifyFirstNote action='delete a map' />
      ) : confirming === 'delete' ? (
        <form
          className='grid gap-3'
          data-delete-map-confirm=''
          onSubmit={(e) => {
            e.preventDefault();
            if (typedDeleteWords(typed) && !busy) handleDelete();
          }}
        >
          <FormField id={typedId} label={`Type ${DELETE_MAP_WORDS} to confirm`} align='start'>
            <TextInput
              value={typed}
              onChange={(e) => setTyped(e.target.value)}
              autoComplete='off'
              autoCapitalize='characters'
              spellCheck={false}
              disabled={busy}
            />
          </FormField>
          <div className='grid grid-row gap-2'>
            <MapActionButton type='submit' danger busy={busy} disabled={!typedDeleteWords(typed)}>
              Confirm and delete
            </MapActionButton>
            <MapActionButton
              quiet
              disabled={busy}
              onClick={() => {
                setConfirming(null);
                setTyped('');
              }}
            >
              Keep it
            </MapActionButton>
          </div>
        </form>
      ) : confirming === 'give' ? (
        <div className='grid gap-2' data-give-map>
          <p className='text-sm'>
            {heir.name} becomes the map’s owner, and you leave it. Its trips and photos stay on it.
          </p>
          <div className='grid grid-row gap-2'>
            <MapActionButton busy={busy} onClick={handleGive}>
              Yes, give it to {heir.name}
            </MapActionButton>
            <MapActionButton quiet disabled={busy} onClick={() => setConfirming(null)}>
              Keep it
            </MapActionButton>
          </div>
        </div>
      ) : (
        <div className='grid grid-row gap-2'>
          {heir ? <MapActionButton onClick={() => setConfirming('give')}>Give it to {heir.name} instead</MapActionButton> : null}
          <MapActionButton danger onClick={() => setConfirming('delete')}>
            Delete map
          </MapActionButton>
        </div>
      )}
      {error ? (
        <p role='alert' className='text-sm text-status-critical'>
          {error}
        </p>
      ) : null}
    </section>
  );
}

export default DeleteMapSection;
