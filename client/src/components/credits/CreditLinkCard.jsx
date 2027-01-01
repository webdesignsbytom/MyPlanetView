import React from 'react';
import { FaGlobeAmericas } from 'react-icons/fa';
// Components
import AppLink from '@/components/common/AppLink';
import PlaneArrow from '@/components/common/PlaneArrow';
import CreditLine from './CreditLine';
// Utils
import { pluralCount } from '@/utils/functions/plural';

// A link in a card: gold on navy, navy on cream (light and dark mode), underlined
const LINK = 'text-colour6 underline underline-offset-2 hover:brightness-75';

// The photo's box at the top of the card, as on a credit's tile (CreditRow)
const BOX = 'grid aspect-[3/2] w-full place-items-center overflow-hidden bg-atlas-field';

// The cover photo over the whole box (a panorama too), loaded as it nears the screen (a section's page has a card for each of up to
// two hundred countries), hidden from screen readers as the name under it says where it goes
function CoverPicture({ picture }) {
  if (!picture?.src) {
    return (
      <span aria-hidden='true' className={`${BOX} text-4xl text-atlas-gold`}>
        <FaGlobeAmericas />
      </span>
    );
  }
  return (
    <span aria-hidden='true' className={`${BOX} relative`}>
      <picture className='contents' data-credit-card-picture=''>
        {picture.avif ? <source type='image/avif' srcSet={picture.avif} sizes='(min-width: 40rem) 24rem, 100vw' /> : null}
        {picture.webp ? <source type='image/webp' srcSet={picture.webp} sizes='(min-width: 40rem) 24rem, 100vw' /> : null}
        <img src={picture.src} alt='' loading='lazy' decoding='async' className='absolute inset-0 h-full w-full object-cover' />
      </picture>
    </span>
  );
}

/**
 * A card that opens one of the credits' pages (1 Jan 2027, the user's wish: each section "nice
 * looking buttons that load another page", and "a card for each country with a random photo"),
 * as a credit's tile looks: one of its photos at random across its top (`cover`, an entry, with
 * its own credit under it, as every photo on the site is credited where it shows), its name (a
 * link that covers the whole card), how many photos it holds, where they show when said (`where`),
 * and "See the photos" with the plane arrow. Pointed at, the card is a shade lighter, never lifted
 * (the user's choice for the challenges' tickets). `id` goes on data-credit-card.
 */
function CreditLinkCard({ id, to, title, count, where = '', cover = null }) {
  return (
    <li
      data-credit-card={id}
      className='relative grid content-start overflow-hidden rounded-lg bg-atlas-raised transition-[filter] has-[a:hover]:brightness-[1.08]'
    >
      <CoverPicture picture={cover?.picture} />
      <div className='grid min-w-0 content-start gap-1.5 px-4 pb-4 pt-3 text-sm leading-snug'>
        {/* Lifted over the card's link, so its own links can be pressed */}
        {cover?.picture?.src ? <CreditLine item={cover} linkClass={LINK} className='relative z-10 text-xs text-atlas-muted' /> : null}
        <p className='text-lg font-semibold leading-snug'>
          <AppLink
            to={to}
            label={title}
            className='text-atlas-title underline-offset-4 after:absolute after:inset-0 after:rounded-[inherit] hover:underline'
          />
        </p>
        <p className='font-semibold text-atlas-muted' data-credit-card-count=''>
          {pluralCount(count, 'photo')}
        </p>
        {where ? <p>{where}</p> : null}
        <p aria-hidden='true' className='grid grid-flow-col items-center justify-start gap-1.5 pt-1 font-semibold text-colour6'>
          See the photos
          <PlaneArrow />
        </p>
      </div>
    </li>
  );
}

export default CreditLinkCard;
