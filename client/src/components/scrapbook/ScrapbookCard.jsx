import React, { memo } from 'react';
// Icons
import { FaLandmark } from 'react-icons/fa';
// Utils
import { countryName } from '@/utils/map/countries';
import { modelForLandmark } from '@/utils/map/celebrationModels';
import { modelPictures } from '@/utils/scrapbook/modelPictures';
import { artTilt } from '@/utils/scrapbook/scrapbook';
import { seenWhen } from '@/utils/scrapbook/sights';
import { plural } from '@/utils/functions/plural';

/**
 * A page of the scrapbook as a little card (24 Dec 2026, the user's wish: "little cards load
 * first with a preview of each page. then they can click on" it to open the page): the sight's
 * model stuck on as a sticker (a landmark icon while it has none), its name, where and when it was
 * first seen and its photos, on the postcard's vintage paper, a little askew. A button:
 * `onOpen(landmarkId)` opens its page. `landmark` the landmarks reply's row, once loaded.
 */
function ScrapbookCard({ sight, landmark, onOpen }) {
  const id = sight.landmarkId;
  const model = modelForLandmark(landmark);
  const when = seenWhen(sight);
  const photos = sight.photoCount || 0;
  return (
    <button
      type='button'
      className='scrap-card'
      onClick={() => onOpen(id)}
      style={{ '--turn': `${artTilt(id, 'card', 2).toFixed(2)}deg` }}
      data-scrapbook-card={id}
    >
      <span className='scrap-card-picture' aria-hidden='true'>
        {model ? (
          <img
            src={modelPictures(model)[160]}
            alt=''
            width={Math.round(160 * model.aspect)}
            height={160}
            loading='lazy'
            decoding='async'
            draggable='false'
            className='scrap-model'
          />
        ) : (
          <FaLandmark className='scrap-card-icon' />
        )}
      </span>
      <span className='scrap-card-name'>{sight.name}</span>
      <span className='scrap-card-meta'>
        {countryName(sight.countryCode)}
        {when?.day ? ` · ${when.day}` : ''}
      </span>
      <span className='scrap-card-photos'>{photos ? plural(photos, 'photo') : 'Been here'}</span>
    </button>
  );
}

export default memo(ScrapbookCard);
