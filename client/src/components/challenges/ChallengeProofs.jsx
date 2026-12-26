import React, { useState } from 'react';
// Icons
import { FaTrashAlt } from 'react-icons/fa';
// Api
import { deleteChallengeProof } from '@/api/challengesApi';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { countWords } from '@/utils/challenges/challengeWords';
import { formatDay } from '@/utils/functions/dates';

/**
 * The photos people added as proof, newest first (docs/history/HISTORY.md job 23, the user's wish: "the proof
 * should be added to the challenge as a photo"): each photo as a share link's viewer sees it
 * (never where it was taken), who added it, the thing it ticks or the result's number, their few
 * words and the day it was taken. Your own, or any for the challenge's starter, can be taken off
 * (`onChanged(challenge)` hears the board as it now is).
 */
function ChallengeProofs({ challenge, onChanged }) {
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState(null);
  const proofs = challenge.proofs ?? [];
  const thingOf = new Map((challenge.items ?? []).map((thing) => [thing.id, thing.title]));
  if (!proofs.length) return <p className='text-sm opacity-80'>No photos yet. The first result or thing ticked off shows here.</p>;

  const remove = async (proof) => {
    setBusyId(proof.id);
    setError(null);
    try {
      const { challenge: updated } = await deleteChallengeProof(challenge.id, proof.id);
      onChanged(updated);
    } catch (err) {
      setError(err.friendlyMessage || 'That couldn’t be taken off.');
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className='grid gap-3'>
      <ul className='grid gap-4 sm:grid-cols-2 lg:grid-cols-3' aria-label='Photos added as proof' data-challenge-proofs=''>
        {proofs.map((proof) => {
          const what = proof.itemId ? thingOf.get(proof.itemId) ?? 'A thing on the list' : `+${countWords(challenge, proof.amount ?? 1)}`;
          return (
            <li key={proof.id} className='grid content-start gap-2 overflow-hidden rounded-xl border border-atlas-gold-muted' data-challenge-proof={proof.isYou ? 'yours' : 'theirs'}>
              <img src={proof.photo.displayUrl || proof.photo.thumbUrl} alt={proof.photo.caption || what} loading='lazy' className='aspect-[4/3] w-full object-cover' />
              <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2 px-3 pb-3'>
                <div className='grid min-w-0 gap-0.5 text-sm'>
                  <span className='font-semibold'>
                    {proof.isYou ? 'You' : proof.name}: {what}
                  </span>
                  {proof.note ? <span className='break-words'>“{proof.note}”</span> : null}
                  {proof.photo.takenOn ? <span className='text-xs opacity-80'>Taken {formatDay(proof.photo.takenOn)}</span> : null}
                </div>
                {(proof.isYou || challenge.youStartedIt) && !challenge.settled ? (
                  <MapIconButton label={`Take off ${proof.isYou ? 'your' : `${proof.name}’s`} photo for ${what}`} onClick={() => remove(proof)} busy={busyId === proof.id} danger small>
                    <FaTrashAlt aria-hidden='true' />
                  </MapIconButton>
                ) : null}
              </div>
            </li>
          );
        })}
      </ul>
      <InlineAlert>{error}</InlineAlert>
    </div>
  );
}

export default ChallengeProofs;
