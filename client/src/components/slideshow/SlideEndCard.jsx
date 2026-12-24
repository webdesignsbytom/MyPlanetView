import React, { useId } from 'react';
// Icons
import { FaLandmark } from 'react-icons/fa';
import { IoShareSocial } from 'react-icons/io5';
// Components
import Button from '@/components/common/Button';
import Postmark from '@/components/common/Postmark';
import PassportOfficeStamp from '@/components/passport/PassportOfficeStamp';
// Utils
import { LANDMARK_ICON_FILES } from '@/utils/map/landmarkIconFiles';
import { photoLandmarkKind } from '@/utils/photos/photoLandmarkKind';
// Styles
import '@/styles/prints.css';

// The postmarks' ink: the look's gold, laid on the navy and the photo alike, as the design's
const INK = 'pointer-events-none absolute w-[36%] text-(--atlas-gold) opacity-90';
// The middle's box, inside the postmark's inner ring (Postmark draws it half as big again)
const ICON_BOX = { x: 68, y: 68, width: 64, height: 64 };
// The print's width (below): the room the screen's height leaves it, with "Share" on a phone's
// second row of buttons or without it
const PRINT_WIDTH = 'w-[clamp(min(10rem,100%),calc((100svh_-_29rem)*1.2),min(100%,34rem,calc(44svh*4/3)))]';
const PRINT_WIDTH_SHARING =
  'w-[clamp(min(10rem,100%),calc((100svh_-_32rem)*1.2),min(100%,34rem,calc(44svh*4/3)))] sm:w-[clamp(min(10rem,100%),calc((100svh_-_29rem)*1.2),min(100%,34rem,calc(44svh*4/3)))]';

// The landmark's kind in the middle of its postmark: the user's picture of that kind as a mask in
// the ink (as LandmarkKindIcon draws it), or a classical building for a kind still waiting for one
function LandmarkMiddle({ kind, maskId }) {
  const picture = LANDMARK_ICON_FILES[kind];
  if (!picture) return <FaLandmark {...ICON_BOX} size={ICON_BOX.width} />;
  return (
    <>
      <mask id={maskId} maskUnits='userSpaceOnUse' {...ICON_BOX}>
        <image href={picture} {...ICON_BOX} preserveAspectRatio='xMidYMid meet' />
      </mask>
      <rect {...ICON_BOX} fill='currentColor' mask={`url(#${maskId})`} />
    </>
  );
}

/**
 * A slideshow's end card (19 Dec 2026, the user's design): the site's own stamp at the top (the
 * passport office's, "My Planet View · Official · Passport office", as the contact page has it,
 * in the gold), then the show's first photo (`photo`, the
 * first one it played, a video's still) on an old deckle-edged print (styles/prints.css
 * .deckle-print-aged), tilted, under two gold postmarks,
 * a plane at its top right and, at its bottom left, the kind of place the photo's landmark is
 * (its landmark's icon; mountains under a sun when it has none); then "Play again" and "Shuffle
 * and play", and "Share" when the show can be shared (`onShare`, 19 Dec 2026, the user's wish:
 * Slideshow says what it opens), then what the show adds (`children`: a shared show's "Make your
 * own travel map", a travel offer). The print is decoration: the live caption says the show has ended.
 */
function SlideEndCard({ photo = null, onPlayAgain, onShuffleAndPlay, onShare = null, children = null }) {
  const id = useId().replace(/[^\w-]/g, '');
  const url = photo ? photo.displayUrl || photo.thumbUrl : null;
  const kind = photoLandmarkKind(photo);

  return (
    // Four rows: the room above, 4rem kept for the stamp, the card's middle (the print, the buttons
    // and what the show adds) and the room below, the last three in the middle of the stage. The
    // site's stamp fills the room above and the 4rem (19 Dec 2026, the user's wish: "make it bigger
    // and higher up, dont move the photo but have the stamp fill some space at the top"), up to
    // 11rem; with little room it's the 4rem's, and with none the card scrolls
    <div
      data-slide-end=''
      className='grid h-full w-full grid-rows-[minmax(0,1fr)_4rem_auto_minmax(0,1fr)] justify-items-center overflow-y-auto p-1 text-center'
    >
      {/* The passport office's stamp, as the contact page has it, in the gold; reaching 2rem down
          into the print's top margin, which is empty where it is (the plane's postmark is right) */}
      <div className='row-span-2 row-start-1 -mb-8 grid min-h-0 w-full place-items-center pt-1'>
        <div data-end-office-stamp='' className='aspect-square h-full max-h-44 min-h-0'>
          <PassportOfficeStamp ink='text-(--atlas-gold)' />
        </div>
      </div>
      <div className='row-start-3 grid w-full justify-items-center gap-4'>
        {url ? (
          // As wide as the screen's height leaves room for (the show's header and controls, the
          // buttons, a shared show's invitation and the stamp's 4rem take about 29rem of it), so they stay in view;
          // never under 10rem, nor over 34rem or about two thirds of the screen's height; "Share" on
          // a row of its own on a phone takes 3rem more
          <div
            aria-hidden='true'
            data-end-print={photo.id}
            className={`relative ${onShare ? PRINT_WIDTH_SHARING : PRINT_WIDTH}`}
          >
            {/* Its margins are the postmarks' room round it (a share of this box's width) */}
            <div className='deckle-shadow mx-[7%] my-[9%] -rotate-3'>
              <div className='deckle-print deckle-print-aged'>
                <div className='aspect-[4/3] overflow-hidden bg-atlas-deep'>
                  <img src={url} alt='' decoding='async' className='block size-full object-cover' />
                </div>
              </div>
            </div>
            <Postmark id={`${id}-plane`} waves='left' thinRing className={`${INK} right-0 top-0 rotate-6`} data-end-postmark='plane' />
            <Postmark
              id={`${id}-place`}
              thinRing
              waves='right'
              middle={kind ? <LandmarkMiddle kind={kind} maskId={`${id}-mask`} /> : 'mountains'}
              className={`${INK} bottom-0 left-0 -rotate-6`}
              data-end-postmark='landmark'
              data-landmark-kind={kind || 'none'}
            />
          </div>
        ) : null}
        {/* Side by side at their own widths (a wrapping row sized to fit squeezed them together);
            "Share" under the two on a phone, beside them from sm */}
        <div className='grid grid-cols-[auto_auto] justify-center gap-2 sm:grid-cols-[auto_auto_auto]' data-end-buttons=''>
          <Button onClick={onPlayAgain}>Play again</Button>
          <Button quiet onClick={onShuffleAndPlay}>
            Shuffle and play
          </Button>
          {onShare ? (
            <Button quiet onClick={onShare} ariaLabel='Share this slideshow' className='col-span-2 justify-self-center sm:col-span-1'>
              <IoShareSocial aria-hidden='true' className='self-center' />
              <span>Share</span>
            </Button>
          ) : null}
        </div>
        {children}
      </div>
    </div>
  );
}

export default SlideEndCard;
