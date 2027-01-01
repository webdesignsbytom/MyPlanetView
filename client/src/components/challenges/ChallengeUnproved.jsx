import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaCamera } from 'react-icons/fa';
// Constants
import { mapPath, tripPath } from '@/utils/constants/routes';
// Utils
import { countryName } from '@/utils/map/countries';
import { unprovedWords } from '@/utils/challenges/challengeWords';

// Where each thing's photo belongs: the map page opens it from the link's state (MapExperience)
function linkFor(ref, mapId) {
  switch (ref.kind) {
    case 'country':
    case 'capital':
      return { to: mapPath(mapId), state: { openPanel: 'country', code: ref.code } };
    case 'landmark':
      return { to: mapPath(mapId), state: { openPanel: 'country', code: ref.code, landmarkId: ref.landmarkId } };
    case 'oneShot':
      return { to: mapPath(mapId), state: { openPanel: 'oneShots', itemKey: ref.itemKey } };
    case 'bucket':
      return { to: mapPath(mapId), state: { openPanel: 'bucket' } };
    case 'trip':
      return { to: tripPath(ref.tripId), state: null };
    default:
      return null;
  }
}

const nameOf = (ref) => ref.name || (ref.code ? countryName(ref.code) : 'This one');

/**
 * What of yours still has no photo (docs/history/HISTORY.md job 23, the user's decision: "hand ticks count but
 * we should ask for a photo"): "3 of your landmarks have no photo yet", then each a link to where
 * its photo belongs on the map that counts for you, so the challenge picks it up by itself.
 */
function ChallengeUnproved({ challenge }) {
  const { total = 0, items = [] } = challenge.unproved ?? {};
  if (!total || !challenge.myMap) return null;
  return (
    <section aria-labelledby='challenge-unproved-heading' className='grid gap-2' data-challenge-unproved=''>
      <h3 id='challenge-unproved-heading' className='grid grid-flow-col justify-start items-center gap-2 text-sm font-semibold'>
        <FaCamera aria-hidden='true' className='text-atlas-gold' />
        {unprovedWords(challenge, total)}
      </h3>
      <p className='text-xs opacity-80'>{challenge.photosOnly ? 'They count once they have one.' : 'They count already; a photo backs them up.'} Each opens where its photo goes.</p>
      {/* As many columns as fit, each at least 11rem (22 Dec 2026, the user's wish: two looked silly on a wide card) */}
      <ul className='grid grid-cols-[repeat(auto-fill,minmax(min(100%,11rem),1fr))] gap-x-6 gap-y-1 text-sm' data-unproved-list=''>
        {items.map((ref) => {
          const link = linkFor(ref, challenge.myMap.id);
          const key = `${ref.kind}:${ref.code ?? ''}:${ref.landmarkId ?? ref.capitalKey ?? ref.itemKey ?? ref.bucketItemId ?? ref.tripId ?? ''}`;
          return (
            <li key={key} data-unproved={ref.kind}>
              {link ? (
                <Link to={link.to} state={link.state} className='underline underline-offset-4'>
                  {nameOf(ref)}
                </Link>
              ) : (
                nameOf(ref)
              )}
            </li>
          );
        })}
      </ul>
      {total > items.length ? <p className='text-xs opacity-80'>And {total - items.length} more.</p> : null}
    </section>
  );
}

export default ChallengeUnproved;
