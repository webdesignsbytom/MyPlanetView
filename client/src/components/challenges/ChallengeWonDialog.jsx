import React from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import CelebrationStars from '@/components/map/celebration/CelebrationStars';
import { MedalFace } from '@/components/achievements/CollectionMedal';
// Utils
import { challengeName, countWords, ordinal, resultWords, wonTitle } from '@/utils/challenges/challengeWords';

const METAL = { GOLD: 'gold', SILVER: 'silver', BRONZE: 'bronze' };

/**
 * A finished challenge's medal, shown once as you open it (docs/history/HISTORY.md job 23): the celebration's
 * own parts (CelebrationStars, the medal on its ribbon, MedalFace), as the map's CelebrationDialog
 * draws them, since that one reads the map page's own contexts. "Share" (`onShare`) a picture of
 * it; "Carry on" closes it.
 */
function ChallengeWonDialog({ challenge, unit, onShare, onClose }) {
  const { result } = challenge;
  const metal = METAL[result.medal];
  const title = result.medal === 'GOLD' ? wonTitle(challenge) : `${resultWords(result)} in ${challengeName(challenge.title)}`;
  return createPortal(
    <Modal title={title} onClose={onClose} narrow plainTitle>
      <div className='grid justify-items-center gap-4 text-center' data-challenge-won={result.medal}>
        <div className='relative grid h-56 w-full place-items-center overflow-hidden'>
          <CelebrationStars seed={`challenge-${challenge.id}`} />
          <MedalFace tier={metal} earned large className='relative' />
        </div>
        <p>
          {ordinal(result.rank)} of {result.memberCount}, with {countWords(challenge, result.count, { unit })}.
          {result.medal === 'GOLD' ? ' Your map earns a badge for it.' : ''}
        </p>
        <div className='grid w-full grid-cols-2 gap-2'>
          <Button quiet onClick={onClose}>
            Carry on
          </Button>
          <Button onClick={onShare}>Share</Button>
        </div>
      </div>
    </Modal>,
    document.body,
  );
}

export default ChallengeWonDialog;
