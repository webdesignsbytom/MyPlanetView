import React, { useId } from 'react';
import { createPortal } from 'react-dom';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
// Components
import CloseStamp from '@/components/common/CloseStamp';
import CreditLine from './CreditLine';
// Utils
import { viewerLimit } from '@/utils/credits/creditViewer';

const LINK = 'text-atlas-gold underline underline-offset-2 hover:brightness-110';

/**
 * A credits page photo full screen (20 Dec 2026, the user's wish: "click a image to open it full
 * screen"): on black, as the photo album's viewer, the photo as big as the screen allows (never
 * past MAX_SCALE times its own size), its name and credit under it. The close stamp, Escape or a
 * press on the photo or beside it closes it, focus back on the photo's button (useModalA11y).
 * Over everything, portalled.
 */
function CreditPhotoViewer({ item, onClose }) {
  const dialogRef = useModalA11y(onClose);
  const titleId = useId();
  const { picture } = item;

  return createPortal(
    <div
      ref={dialogRef}
      role='dialog'
      aria-modal='true'
      aria-labelledby={titleId}
      className='fixed inset-0 z-50 grid grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] gap-3 bg-photo-stage px-3 pt-16 pb-4 text-atlas-cream sm:px-6'
      // The atlas's cream and gold on the black in light or dark mode
      data-keep-navy=''
      data-credit-viewer={item.id}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      {/* First, so it takes the focus as the viewer opens */}
      <div className='absolute top-3 right-3'>
        <CloseStamp label='Close the photo' onClick={onClose} />
      </div>
      <div className='grid min-h-0 cursor-zoom-out grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center' onClick={onClose}>
        <picture className='contents'>
          {picture.avif ? <source type='image/avif' srcSet={picture.avif} sizes='100vw' /> : null}
          {picture.webp ? <source type='image/webp' srcSet={picture.webp} sizes='100vw' /> : null}
          <img src={picture.full || picture.src} alt={item.name} style={viewerLimit(picture)} className='h-full w-full object-contain' data-credit-viewer-photo='' />
        </picture>
      </div>
      <div className='grid justify-items-center gap-1 text-center'>
        <h2 id={titleId} className='text-lg font-semibold leading-snug'>
          {item.name}
        </h2>
        <CreditLine item={item} linkClass={LINK} className='text-sm' />
      </div>
    </div>,
    document.body,
  );
}

export default CreditPhotoViewer;
