import React from 'react';
import { Link } from 'react-router-dom';
import { FaGlobeAmericas } from 'react-icons/fa';
// Utils
import { creditElementId } from '@/utils/credits/creditSections';

// A link in a card: gold on navy, navy on cream (light and dark mode), underlined
const LINK = 'text-colour6 underline underline-offset-2 hover:brightness-75';

// A credit's link to another site, in a new tab as the credits under the photos are
function OutLink({ href, children }) {
  if (!href) return children;
  return (
    <a href={href} target='_blank' rel='noopener noreferrer' className={LINK}>
      {children}
    </a>
  );
}

// The photo, small beside its credit (or the globe's icon for a picture with no copy to show)
function CreditPicture({ picture }) {
  const box = 'grid h-14 w-20 place-items-center overflow-hidden rounded-md bg-atlas-raised';
  if (!picture?.src) {
    return (
      <span aria-hidden='true' className={`${box} text-2xl text-atlas-gold`}>
        <FaGlobeAmericas />
      </span>
    );
  }
  return (
    <picture className={box} data-credit-picture=''>
      {picture.avif ? <source type='image/avif' srcSet={picture.avif} sizes='5rem' /> : null}
      {picture.webp ? <source type='image/webp' srcSet={picture.webp} sizes='5rem' /> : null}
      <img src={picture.src} alt='' loading='lazy' decoding='async' className='h-full w-full object-cover' />
    </picture>
  );
}

/**
 * One photo's credit on the credits page (utils/credits/creditSections.js): the photo small, its
 * name, where it shows, "Photo: <author>, <licence>" as under the photo itself (the author linked
 * to the photo's own page, the licence to its text), a link to its page on the site, and what was
 * done to it.
 */
function CreditRow({ item }) {
  return (
    <li id={creditElementId(item.id)} data-credit={item.id} className='grid scroll-mt-6 grid-cols-[5rem_minmax(0,1fr)] items-start gap-3'>
      <CreditPicture picture={item.picture} />
      <div className='grid min-w-0 gap-0.5 text-sm leading-snug'>
        <p className='text-base font-semibold'>{item.name}</p>
        {item.place ? <p className='text-atlas-muted'>{item.place}</p> : null}
        <p className='[overflow-wrap:anywhere]' data-credit-line=''>
          {item.word || 'Photo'}:{' '}
          <OutLink href={item.source}>{item.author || 'Wikimedia Commons'}</OutLink>
          {item.licence ? ', ' : null}
          {item.licence ? <OutLink href={item.licenceUrl}>{item.licence}</OutLink> : null}
        </p>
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
    </li>
  );
}

export default React.memo(CreditRow);
