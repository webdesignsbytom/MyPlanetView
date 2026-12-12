import React, { useId, useRef } from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import ShopPreview from './ShopPreview';
// Utils
import { MAX_ZOOM } from '@/utils/shop/shopRules';

/**
 * The photo and how it looks on the product (docs/API.md "The print shop"): choose one from the
 * device (read in the browser; nothing is sent until an order's price is asked), then move and
 * zoom it in the preview. `note` says how sharp it will print.
 */
function ShopPhotoCard({ product, variant, printFile, choice, onCrop, photo, note, previewLabel }) {
  const uid = useId();
  const input = useRef(null);
  const { picture, busy, error, choose } = photo;

  return (
    <PaperCard title='Your photo' titleId={`${uid}-title`} data-shop-photo={picture ? 'chosen' : 'none'}>
      <div className='mx-auto grid w-full max-w-md'>
        <ShopPreview
          source={picture?.small ?? null}
          product={product}
          variant={variant}
          printFile={printFile}
          orientation={choice.orientation}
          layout={choice.layout}
          crop={choice.crop}
          onCropChange={picture ? onCrop : undefined}
          label={previewLabel}
        />
      </div>
      {picture ? (
        <>
          <p id='shop-preview-help' className='text-sm'>
            Drag your photo, or use the arrow keys, to choose what shows. + and − zoom.
          </p>
          <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
            <label htmlFor={`${uid}-zoom`} className='text-sm'>
              Zoom
            </label>
            <input
              id={`${uid}-zoom`}
              type='range'
              min={1}
              max={MAX_ZOOM}
              step='0.05'
              value={choice.crop.zoom}
              aria-valuetext={`${choice.crop.zoom.toFixed(1)} times`}
              onChange={(e) => onCrop({ ...choice.crop, zoom: Number(e.target.value) })}
              data-shop-zoom=''
              className='w-full cursor-pointer accent-atlas-gold'
            />
          </div>
          {note ? (
            <p className='text-sm' data-shop-sharpness=''>
              {note}
            </p>
          ) : null}
        </>
      ) : (
        <p>Choose a photo of your own to see it on the {product.name.toLowerCase()}. It stays on your device until you order.</p>
      )}
      <InlineAlert>{error}</InlineAlert>
      <input
        ref={input}
        type='file'
        accept='image/jpeg,image/png,image/webp'
        className='sr-only'
        tabIndex={-1}
        aria-hidden='true'
        data-shop-photo-input=''
        onChange={(e) => {
          choose(e.target.files?.[0]);
          e.target.value = '';
        }}
      />
      <Button quiet={Boolean(picture)} busy={busy} onClick={() => input.current?.click()}>
        {picture ? 'Choose another photo' : 'Choose a photo'}
      </Button>
    </PaperCard>
  );
}

export default ShopPhotoCard;
