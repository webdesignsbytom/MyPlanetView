import React from 'react';
import { FaLandmark } from 'react-icons/fa';
// Utils
import { landmarkIconKind } from '@/utils/map/landmarkIconKinds';
import { LANDMARK_ICON_FILES } from '@/utils/map/landmarkIconFiles';

/**
 * A landmark model's icon in a country map's list (CountryMapList; 18 Dec 2026, the user's design
 * and pictures): its kind of place (landmarkIconKinds.js) drawn from the user's picture
 * (landmarkIconFiles.js, written by images/src/tools/landmark-icons.mjs) as a mask in the text's
 * colour, so it's the look's gold. A kind still waiting for its picture shows a classical building.
 * `className` sizes it. Decorative: the landmark's name is beside it.
 */
function LandmarkKindIcon({ model, className = '' }) {
  const kind = landmarkIconKind(model);
  const picture = LANDMARK_ICON_FILES[kind];
  if (!picture) {
    return (
      <span aria-hidden='true' data-landmark-kind={kind} data-kind-icon='stand-in' className={`grid place-items-center ${className}`}>
        <FaLandmark className='h-[80%] w-[80%]' />
      </span>
    );
  }
  return (
    <span
      aria-hidden='true'
      data-landmark-kind={kind}
      data-kind-icon='picture'
      className={`block bg-current mask-contain mask-center mask-no-repeat ${className}`}
      style={{ maskImage: `url("${picture}")` }}
    />
  );
}

export default LandmarkKindIcon;
