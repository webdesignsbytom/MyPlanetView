import React, { useId } from 'react';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import CompassRule from '@/components/common/CompassRule';
import Postmark from '@/components/common/Postmark';
import PassportCover from '@/components/passport/PassportCover';
import { ARC_PATH, PASSPORT_STAMPS, drawStamp } from '@/components/common/passportStampArt';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { coverBoard, passportCover } from '@/utils/passport/passportBook';

// Two of the passport's pages loose behind its cover, each turned a little and showing a stamp
// where it peeks out (the user's picture: papers behind the passport). `stamp`: one of the
// backdrops' stamps (PASSPORT_STAMPS), in the deep red ink that shows on cream paper
const PAGES = [
  { stamp: 2, rotate: 10, className: 'translate-x-[9%] -translate-y-[3%] rotate-[7deg]' },
  { stamp: 0, rotate: -8, className: 'translate-x-[4%] -translate-y-[1%] rotate-[3deg]' },
];

/**
 * The closed passport, as the passport page draws its cover (PassportCover): the map's own,
 * in its plan's leather and foil and any colour chosen for it, with the map's name on it. Laid
 * out at the passport page's size (24rem wide) and drawn smaller with `zoom`, so its lettering
 * keeps its proportions; less on a phone, least on one held sideways. A gold "Welcome aboard"
 * postmark over its corner. Decorative.
 */
function WelcomePassport({ map }) {
  const id = useId();
  const cover = passportCover(map.plan);
  return (
    <div
      aria-hidden='true'
      data-welcome-passport={map.plan?.id || 'FREE'}
      className='relative justify-self-center pb-8 pl-2 pr-16 pt-8 [zoom:0.46] nophone:[zoom:0.56] sideways:[zoom:0.4]'
    >
      <div style={coverBoard(map.passportColour, map.passportLettering)} className={`poster-look relative w-96 ${cover.look}`}>
        {PAGES.map((page, i) => (
          <div
            key={page.stamp}
            data-welcome-page=''
            className={`absolute inset-0 overflow-hidden rounded-l-[0.25rem] rounded-r-[0.75rem] border border-(--page-edge) bg-paper-cream [box-shadow:0_2px_10px_var(--atlas-shadow)] ${page.className}`}
          >
            <svg viewBox='-80 -80 160 160' focusable='false' className='absolute -right-[10%] top-[4%] w-[52%] overflow-visible'>
              <defs>
                <path id={`${id}-arc-${i}`} d={ARC_PATH} />
              </defs>
              {drawStamp({ ...PASSPORT_STAMPS[page.stamp], x: 0, y: 0, rotate: page.rotate }, `${id}-arc-${i}`, 'opacity-60', 'deep')}
            </svg>
          </div>
        ))}
        <PassportCover map={map} picture />
      </div>
      <Postmark
        id={`${id}-postmark`}
        thinRing
        top='WELCOME'
        bottom='ABOARD'
        className='absolute bottom-0 right-0 block h-auto w-36 -rotate-12 text-atlas-gold opacity-90'
        data-welcome-postmark=''
      />
    </div>
  );
}

/**
 * The welcome (19 Dec 2026, the user's wish and picture: "a welcome panel that shows up after the
 * map loads for the first time for new people … in our double border style and using our passport
 * design"): the atlas card's double gold edge round the map's own closed passport beside "Welcome
 * to My Planet View", a compass star between gold lines, the words and "Start exploring". The
 * Modal's `hero` draws it all, so its heading is the dialog's own title and the close stamp sits in
 * its corner. MapExperience opens it once per account (utils/map/welcome.js), before "Where have
 * you been?" and the tips, which follow it. "Start exploring", Escape, the close stamp and the
 * dimmed map all close it.
 */
function WelcomeDialog({ map, onClose }) {
  return (
    <Modal
      title={`Welcome to ${CompanyName}`}
      roomy
      onClose={onClose}
      hero={(titleId) => (
        <div data-welcome='' className='grid items-center gap-x-6 gap-y-4 px-6 pt-6 sm:grid-cols-[auto_minmax(0,1fr)] sm:pl-4 sm:pr-8'>
          <WelcomePassport map={map} />
          <div className='grid justify-items-center gap-4 text-center'>
            <h2 id={titleId} className='text-balance font-atlas text-3xl italic leading-tight nophone:text-4xl'>
              Welcome to <span className='block'>{CompanyName}</span>
            </h2>
            <CompassRule className='max-w-56' data-welcome-rule='' />
            {/* A line breaks only between its sentences */}
            <p className='text-balance font-atlas text-lg italic'>
              <span className='whitespace-nowrap'>Your travels.</span> <span className='whitespace-nowrap'>Your memories.</span>{' '}
              <span className='whitespace-nowrap'>Your world.</span>
            </p>
            <Button onClick={onClose}>Start exploring</Button>
          </div>
        </div>
      )}
    />
  );
}

export default WelcomeDialog;
