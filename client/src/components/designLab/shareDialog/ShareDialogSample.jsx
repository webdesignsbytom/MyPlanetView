import React from 'react';
// Components
import SharePassSample from './SharePassSample';
import ShareHeroSample from './ShareHeroSample';
import ShareTabsSample from './ShareTabsSample';

// Each design's sample (utils/designLab/shareDialogOptions.js)
const SAMPLES = { pass: SharePassSample, hero: ShareHeroSample, tabs: ShareTabsSample };

/** One of the share dialog's designs, by its id, drawn on the lab's page with the sample map. */
export default function ShareDialogSample({ design }) {
  const Sample = SAMPLES[design];
  return Sample ? <Sample /> : null;
}
