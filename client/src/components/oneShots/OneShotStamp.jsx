import React from 'react';
// Icons
import { FaMountain, FaPaw, FaRoute } from 'react-icons/fa';
// Components
import RoundStamp from '@/components/common/RoundStamp';
// Utils
import { ONE_SHOTS_NAME, ONE_SHOT_LIST_LABELS, ONE_SHOT_TICK_WORDS } from '@/utils/oneShots/oneShotWords';

// Each list's emblem over the band
const EMBLEMS = Object.freeze({ WILDLIFE: FaPaw, WONDERS: FaMountain, JOURNEYS: FaRoute });

/**
 * A first tick's rubber stamp on its celebration (20 Dec 2026, the user's wish: the card "doesnt
 * look great"): the passport office's round stamp (RoundStamp) in gold, "Life's One Shots" round
 * the top, the list round the foot, its emblem (a paw, a mountain, a route) over the band and
 * "Seen it" or "Done it" knocked out of it. Not a passport stamp (the user, 24 Nov 2026: nothing
 * in the passport yet). Decoration: the card says it in words.
 */
function OneShotStamp({ list, className = '' }) {
  const Emblem = EMBLEMS[list] || EMBLEMS.WILDLIFE;
  const word = (ONE_SHOT_TICK_WORDS[list] || ONE_SHOT_TICK_WORDS.WILDLIFE).toUpperCase();
  return (
    <RoundStamp
      top={ONE_SHOTS_NAME.toUpperCase()}
      foot={(ONE_SHOT_LIST_LABELS[list] || ONE_SHOT_LIST_LABELS.WILDLIFE).toUpperCase()}
      band={`${word} IT`}
      ink='text-atlas-gold'
      tilt={-10}
      className={className}
      data-one-shot-stamp={list}
      emblem={<Emblem x='99' y='54' size='42' />}
    />
  );
}

export default OneShotStamp;
