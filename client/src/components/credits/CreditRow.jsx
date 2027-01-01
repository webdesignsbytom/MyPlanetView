import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaGlobeAmericas } from 'react-icons/fa';
// Components
import CreditLine from './CreditLine';
import CreditPhotoViewer from './CreditPhotoViewer';
// Utils
import { creditElementId } from '@/utils/credits/creditSections';

// A link in a card: gold on navy, navy on cream (light and dark mode), underlined
const LINK = 'text-colour6 underline underline-offset-2 hover:brightness-75';

// The photo's box at the top of its credit's tile, the tile's whole width, a photo's shape (beside
// the credit, 7rem wide, until 25 Dec 2026, the user's wish: "all the images could use more space")
const BOX = 'grid aspect-[3/2] w-full place-items-center overflow-hidden bg-atlas-field';

// The photo at the top of its credit, over its whole box whatever its shape (a panorama too), a button that opens it full screen (or the globe's icon for
// a picture with no copy to show)
function CreditPicture({ item, onOpen }) {
  const { picture } = item;
  if (!picture?.src) {
    return (
      <span aria-hidden='true' className={`${BOX} text-4xl text-atlas-gold`}>
        <FaGlobeAmericas />
      </span>
    );
  }
  return (
    <button
      type='button'
      onClick={onOpen}
      aria-label={`Show the photo of ${item.name} full screen`}
      className={`${BOX} relative cursor-zoom-in transition hover:brightness-110`}
      data-credit-open=''
    >
      <picture className='contents' data-credit-picture=''>
        {picture.avif ? <source type='image/avif' srcSet={picture.avif} sizes='(min-width: 40rem) 24rem, 100vw' /> : null}
        {picture.webp ? <source type='image/webp' srcSet={picture.webp} sizes='(min-width: 40rem) 24rem, 100vw' /> : null}
        <img src={picture.src} alt='' loading='lazy' decoding='async' className='absolute inset-0 h-full w-full object-cover' />
      </picture>
    </button>
  );
}

/**
 * One photo's credit on the credits page (utils/credits/creditSections.js), a tile: the photo at
 * its top, pressed to see it full screen (CreditPhotoViewer), its name, where it shows, "Photo: <author>,
 * <licence>" as under the photo itself (the author linked to the photo's own page, the licence to
 * its text), a link to its page on the site, and what was done to it.
 */
function CreditRow({ item }) {
  const [viewing, setViewing] = useState(false);
  return (
    <li
      id={creditElementId(item.id)}
      data-credit={item.id}
      className='grid scroll-mt-6 content-start overflow-hidden rounded-lg bg-atlas-raised'
    >
      <CreditPicture item={item} onOpen={() => setViewing(true)} />
      <div className='grid min-w-0 content-start gap-1 px-4 pb-4 pt-3 text-sm leading-snug'>
        <p className='text-base font-semibold'>{item.name}</p>
        {item.place ? <p className='text-atlas-muted'>{item.place}</p> : null}
        <CreditLine item={item} linkClass={LINK} />
        {/* In a sentence, as a link on a line of its own is too small a target to tap (WCAG 2.5.8) */}
        {item.link ? (
          <p>
            In the{' '}
            <Link to={item.link.to} className={LINK}>
              {item.link.label}
            </Link>
            .
          </p>
        ) : null}
        {item.note ? <p className='text-atlas-muted'>{item.note}</p> : null}
      </div>
      {viewing ? <CreditPhotoViewer item={item} onClose={() => setViewing(false)} /> : null}
    </li>
  );
}

export default React.memo(CreditRow);
