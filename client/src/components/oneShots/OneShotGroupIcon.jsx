import React from 'react';
// Icons
import { FaBinoculars } from 'react-icons/fa';
// Utils
import { ONE_SHOT_GROUP_ICONS } from '@/utils/oneShots/oneShotGroupIcons';

/**
 * A Life's One Shots group's icon in its chapter index (OneShotChapters; 17 Dec 2026, the user's
 * redesign): the user's own picture (utils/oneShots/oneShotGroupIcons.js, written by
 * images/src/tools/one-shot-icons.mjs; every group has one since the same day's second lot) as a
 * mask in the text's colour, so it's the look's gold and follows Black and white. A group added
 * before its picture shows the panel's binoculars. `className` sizes it. Decorative: the group's
 * name is beside it.
 */
function OneShotGroupIcon({ list, group, className = '' }) {
  const picture = ONE_SHOT_GROUP_ICONS[`${list}:${group}`];
  if (!picture) {
    return (
      <span aria-hidden='true' data-group-icon='stand-in' className={`grid place-items-center ${className}`}>
        <FaBinoculars className='h-[85%] w-[85%]' />
      </span>
    );
  }
  return (
    <span
      aria-hidden='true'
      data-group-icon='picture'
      className={`block bg-current mask-contain mask-center mask-no-repeat ${className}`}
      style={{ maskImage: `url("${picture}")` }}
    />
  );
}

export default OneShotGroupIcon;
