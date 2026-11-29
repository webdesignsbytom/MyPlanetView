import React from 'react';
import CreditLinks from './HomeCreditLinks';

/**
 * A destination's photo, with its credit, and words (a native modal <dialog>, opened by its parent
 * from a card).
 */
export default function HomePlaceDialog({ dialogRef, place, onClose }) {
  return (
    <dialog ref={dialogRef} aria-labelledby='home-place-title'>
      <div className='dialoghead'>
        <h2 id='home-place-title'>{place?.country ?? ''}</h2>
        <button type='button' aria-label='Close' onClick={onClose}>
          ×
        </button>
      </div>
      {place ? (
        <>
          <img className='detailphoto' src={place.image} alt={place.site} />
          <p className='photo-credit' data-photo-credit=''>
            Photo: <CreditLinks credit={place.credit} />
          </p>
          <h3>{place.site}</h3>
          <p>{place.detail}</p>
        </>
      ) : null}
    </dialog>
  );
}
