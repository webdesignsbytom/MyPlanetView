import React from 'react';
// Icons
import { FaPassport } from 'react-icons/fa';
// Components
import PanelEmptyState from '@/components/map/PanelEmptyState';
import { useAtlasLook } from '@/components/site/siteLook';

/**
 * The passport page while the book loads (16 Dec 2026, the user's wishes: "a passport shaped
 * loading container" like the photo album's, then "the extra borders around the passport one as
 * well so it matches"): the album's loading page in a closed passport's shape, a dashed ring
 * turning round a passport stamp over faint passport stamps, in the gold-edged card the album's
 * panel has (the atlas card), in the middle of its column. A status: "Opening the passport…".
 */
function PassportLoading() {
  const atlas = useAtlasLook();
  return (
    <div
      data-passport-loading=''
      className={`${atlas ? 'atlas-card' : 'ticket-edge bg-paper-cream'} grid w-full max-w-[22rem] justify-self-center p-5 md:max-w-[26rem]`}
    >
      <PanelEmptyState busy shape='passport' icon={<FaPassport />} title='Opening the passport…' />
    </div>
  );
}

export default PassportLoading;
