import React, { useState } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FaShareAlt } from 'react-icons/fa';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import MomentForm from '@/components/moments/MomentForm';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import BucketPhotos from './BucketPhotos';
// Utils
import { bucketDoneWords } from '@/utils/bucketList/bucketWords';
import { listNames, momentCompany } from '@/utils/moments/peopleMet';

/**
 * A bucket list item ticked off (10 Dec 2026, the user's wish), over the panel (portalled): its
 * photos, when and where, who did it and the story, then "Share a picture" (`onShare`: "I
 * ticked something off my bucket list", the map's own people). The map's editors (`canEdit`)
 * change the tick (the moment form: `form`, MomentForm's props) or take it off (`onUntick`,
 * asked first: the moment goes, its photos stay on the map); one whose email isn't verified
 * yet (`locked`) is told why. `onChanged()` hears a change saved.
 */
function BucketDoneDialog({ item, travellers = [], canEdit = false, locked = false, form = null, onShare = null, onChanged, onUntick, onClose }) {
  const [editing, setEditing] = useState(false);
  const [asking, setAsking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const moment = item.moment;
  // Who it was done with, as a moment's card says it: never the map's own people, then the
  // people met there (15 Dec 2026)
  const names = momentCompany(moment, travellers);
  const when = bucketDoneWords(moment);

  const untick = async () => {
    setBusy(true);
    setError('');
    try {
      await onUntick(item.id);
    } catch (err) {
      setError(err?.friendlyMessage || 'That couldn’t be taken off. Please try again.');
      setBusy(false);
    }
  };

  return createPortal(
    <Modal title={item.title} onClose={onClose}>
      <div className='grid gap-4' data-bucket-done={item.id}>
        {editing && form ? (
          <MomentForm
            {...form}
            moment={moment}
            onSaved={() => {
              setEditing(false);
              onChanged?.();
            }}
            onCancel={() => setEditing(false)}
          />
        ) : (
          <>
            <BucketPhotos key={(moment?.photos || []).map((p) => p.id).join()} photos={moment?.photos} title={item.title} />
            <div className='paper-aged grid gap-1 rounded-sm border-2 border-dashed border-poster-red/50 px-3 py-2'>
              <p className='font-semibold text-poster-red-deep'>Done{when ? `: ${when}` : ''}</p>
              {names.length ? <p className='text-sm'>With {listNames(names)}</p> : null}
              {moment?.text ? <p className='whitespace-pre-line text-sm'>{moment.text}</p> : null}
              {moment?.hidden ? <p className='text-xs opacity-80'>Hidden from viewers: only you and the editors see it.</p> : null}
            </div>
            {item.notes ? <p className='whitespace-pre-line text-sm opacity-80'>{item.notes}</p> : null}

            <InlineAlert>{error}</InlineAlert>
            {asking ? (
              <div className='grid gap-2' role='group' aria-label='Take it off the list of things done?'>
                <p className='text-sm'>Take it off? It goes back to the things still to do. Its photos stay on the map.</p>
                <div className='grid gap-2 sm:grid-cols-2'>
                  <Button danger busy={busy} onClick={untick}>
                    Take it off
                  </Button>
                  <Button quiet onClick={() => setAsking(false)}>
                    Keep it
                  </Button>
                </div>
              </div>
            ) : (
              <div className='grid gap-2 sm:grid-cols-2'>
                {onShare ? (
                  <Button onClick={() => onShare(item)}>
                    <FaShareAlt aria-hidden='true' className='self-center text-sm' />
                    <span>Share a picture</span>
                  </Button>
                ) : null}
                {canEdit && !locked && form ? (
                  <Button quiet onClick={() => setEditing(true)}>
                    Change
                  </Button>
                ) : null}
                {canEdit && !locked ? (
                  <Button quiet onClick={() => setAsking(true)}>
                    Take it off
                  </Button>
                ) : null}
              </div>
            )}
            {canEdit && locked ? <VerifyFirstNote action='change the bucket list' /> : null}
          </>
        )}
      </div>
    </Modal>,
    document.body,
  );
}

export default BucketDoneDialog;
