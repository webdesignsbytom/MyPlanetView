import React, { useId, useState } from 'react';
// Icons
import { FaPen, FaTrashAlt } from 'react-icons/fa';
// Api
import { deletePhotoTag, renamePhotoTag } from '@/api/travelApi';
// Components
import MapActionButton from '@/components/map/MapActionButton';
import ConfirmModal from '@/components/modals/ConfirmModal';
import TextInput from '@/components/ui/TextInput';
// Utils
import { PHOTO_TAG_MAX, photoCountWords } from '@/utils/photos/photoSearch';

/**
 * The tag the album's search is showing, for the map's editors (docs/API.md "Photo tags and
 * search"; docs/history/HISTORY.md job 11): "Rename tag" (on every photo that has it, whatever its capitals;
 * a photo with the new name already keeps one) and "Delete tag" (taken off every photo, asked
 * first; the photos stay). `onChanged(reply, { renamed } | { removed: true })` has the map's tags
 * as they are now.
 */
function AlbumTagActions({ mapId, tag, count = null, onChanged }) {
  const uid = useId();
  const [renaming, setRenaming] = useState(false);
  const [name, setName] = useState(tag);
  const [asking, setAsking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const rename = async (event) => {
    event.preventDefault();
    const to = name.trim();
    if (!to || to === tag) {
      setRenaming(false);
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const reply = await renamePhotoTag(mapId, tag, to);
      setRenaming(false);
      onChanged(reply, { renamed: reply.tag });
    } catch (err) {
      setError(err.friendlyMessage || 'The tag couldn’t be renamed. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  const remove = async () => {
    setAsking(false);
    setBusy(true);
    setError(null);
    try {
      onChanged(await deletePhotoTag(mapId, tag), { removed: true });
    } catch (err) {
      setError(err.friendlyMessage || 'The tag couldn’t be deleted. Please try again.');
      setBusy(false);
    }
  };

  return (
    <div className='grid gap-2' data-tag-actions=''>
      {renaming ? (
        <form onSubmit={rename} aria-label={`Rename the tag ${tag}`} className='grid gap-2 sm:grid-cols-[minmax(0,16rem)_auto_auto] sm:items-end'>
          <div className='grid gap-1'>
            <label htmlFor={`${uid}-name`} className='text-sm font-medium'>
              New name
            </label>
            <TextInput id={`${uid}-name`} value={name} onChange={(e) => setName(e.target.value)} maxLength={PHOTO_TAG_MAX + 2} autoComplete='off' />
          </div>
          <MapActionButton type='submit' busy={busy} disabled={busy}>
            Save
          </MapActionButton>
          <MapActionButton quiet onClick={() => setRenaming(false)} disabled={busy}>
            Cancel
          </MapActionButton>
        </form>
      ) : (
        <div className='grid gap-2 sm:grid-flow-col sm:justify-start'>
          <MapActionButton
            quiet
            onClick={() => {
              setName(tag);
              setRenaming(true);
            }}
            disabled={busy}
          >
            <FaPen aria-hidden='true' />
            <span>Rename tag</span>
          </MapActionButton>
          <MapActionButton danger onClick={() => setAsking(true)} disabled={busy} busy={busy}>
            <FaTrashAlt aria-hidden='true' />
            <span>Delete tag</span>
          </MapActionButton>
        </div>
      )}
      {error ? (
        <p role='alert' className='text-sm text-status-critical'>
          {error}
        </p>
      ) : null}
      {asking ? (
        <ConfirmModal
          portal
          danger
          header='Delete this tag?'
          message={`${tag} comes off ${count ? photoCountWords(count) : 'every photo that has it'}. The photos themselves stay.`}
          confirmLabel='Delete tag'
          onConfirm={remove}
          onClose={() => setAsking(false)}
        />
      ) : null}
    </div>
  );
}

export default AlbumTagActions;
