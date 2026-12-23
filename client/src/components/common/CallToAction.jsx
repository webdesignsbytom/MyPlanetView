import React from 'react';
// Icons
import { FiArrowRight } from 'react-icons/fi';
// Utils
import { backToMapPicture } from '@/utils/layout/backToMapPhoto';
// Components
import AppLink from './AppLink';
// Styles
import '@/styles/stubTicket.css';

// The photo is the banner's whole width on a phone and a little under half of it from lg
const PHOTO_SIZES = '(min-width: 1024px) 40vw, 100vw';

// A punched notch where the perforation meets the ticket's edge, showing the page's ground (as
// common/StubTicket's): one at the perforation's left or top end, one at its right or bottom end;
// over the dashed line drawn across the photo (stub-ticket-line, z 1)
const NOTCH = 'absolute z-[2] size-5 rounded-full border border-atlas-gold atlas-leather';

// A button's words with an arrow after them, as components/common/ButtonLink draws it. On a phone
// the two buttons stack at one width: the words start at the left and the arrow sits at the right,
// with the same padding on both (btn-paper's own is narrower), so the words start at one point and
// the arrows line up (23 Dec 2026, the user's report)
const BUTTON = 'grid-flow-col justify-between gap-2 [--btn-pad-x:1.75rem] [--btn-size:1rem]';
const withArrow = (label) => (
  <>
    <span>{label}</span>
    <FiArrowRight aria-hidden='true' />
  </>
);

// The kicker over the title, unless a banner says otherwise
export const CTA_KICKER = 'Your travel map';

/**
 * A page's closing banner (20 Dec 2026, the user's wish: the Pricing page's "photo on the right",
 * "for all the back to map ctas on every page", in "the same style of this choose your travel class
 * container", with "a image of a map"): About's banner to the plans' ticket (styles/stubTicket.css,
 * navy in light mode and cream in dark). Its kicker and h2, a dashed line under them running across
 * to the photo's part, then its words, the burgundy button (`link`, AppLink's own props: to, label,
 * description) and a quieter second one (`secondLink`, the FAQ's "Compare plans"), and from sm
 * a barcode. The photo (`picture`, `{ avif, webp, src, position }` srcsets; a compass on an old map
 * unless given another, utils/layout/backToMapPhoto.js) fills its own part on the right from lg, out
 * to the ticket's edge, behind a dashed perforation punched at both ends; on a phone it comes first,
 * across the top, the perforation under it. Used by every page's banner back to the map (About, the
 * FAQ, the country guides and their index, the month pages, the daily landmark, a trip's page), the
 * Pricing page's (Ha Long Bay) and About's banner to the plans (`name` 'about-plans', its marks
 * `data-about-plans…`; the airport).
 * `photoFitsWords`: from lg the photo is cropped to the words' height instead of setting the
 * banner's own, so a tall photo leaves no empty room under the buttons (24 Dec 2026, the user's
 * report on the home page's "Your map is free"; `data-photo-fits`).
 */
function CallToAction({ headingId, kicker = CTA_KICKER, title, text, link, secondLink = null, picture = null, name = 'call-to-action', photoFitsWords = false }) {
  const photo = picture || backToMapPicture();
  return (
    <section
      aria-labelledby={headingId}
      {...{ [`data-${name}`]: '' }}
      className='stub-ticket relative grid w-full overflow-hidden lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]'
    >
      <div className='grid content-start'>
        <div className='grid justify-items-start gap-4 px-6 pb-5 pt-8 sm:px-10 sm:pt-10'>
          <p data-cta-kicker='' className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{kicker}</p>
          <h2 id={headingId} className='text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
            {title}
          </h2>
        </div>
        {/* Under the title, across to the perforation down the card */}
        <span aria-hidden='true' {...{ [`data-${name}-line`]: 'across' }} className='border-t-2 border-dashed border-atlas-gold-muted' />
        <div className='grid justify-items-start gap-5 px-6 pb-8 pt-5 sm:px-10 sm:pb-10'>
          <p data-cta-text='' className='max-w-prose leading-relaxed'>{text}</p>
          <div className='grid w-full grid-cols-[minmax(0,auto)_auto] items-end justify-between gap-4'>
            {secondLink ? (
              <div data-cta-buttons='' className='grid gap-3 sm:grid-cols-[auto_auto]'>
                <AppLink {...link} label={withArrow(link.label)} className={`btn-atlas ${BUTTON}`} />
                <AppLink {...secondLink} label={withArrow(secondLink.label)} className={`btn-paper ${BUTTON}`} />
              </div>
            ) : (
              <AppLink {...link} label={withArrow(link.label)} className={`btn-atlas ${BUTTON}`} />
            )}
            {/* None on a phone, where the buttons need the row */}
            <span aria-hidden='true' data-barcode='' className='atlas-barcode hidden h-9 w-16 sm:block' />
          </div>
        </div>
      </div>
      {/* The photo's own part: the perforation down its left from lg (under it on a phone, where
          it comes first), punched at both ends. The photo runs out to the ticket's edge, past its
          dashed line, and the ticket's own rounded corners cut it off (the section's
          overflow-hidden), so its outer corners are the card's curve exactly */}
      <div
        aria-hidden='true'
        {...{ [`data-${name}-line`]: 'down' }}
        className='relative order-first grid border-b-2 border-dashed border-atlas-gold-muted lg:order-none lg:border-b-0 lg:border-l-2'
      >
        <span className={`${NOTCH} -bottom-2.5 -left-2.5`} />
        <span className={`${NOTCH} -bottom-2.5 -right-2.5 lg:-left-2.5 lg:-top-2.5 lg:bottom-auto lg:right-auto`} />
        <picture
          {...{ [`data-${name}-photo`]: photo.key || '' }}
          data-photo-fits={photoFitsWords || undefined}
          className={`block aspect-[2/1] bg-atlas-deep lg:aspect-auto ${photoFitsWords ? 'lg:relative' : ''}`}
        >
          <source type='image/avif' srcSet={photo.avif} sizes={PHOTO_SIZES} />
          <img
            src={photo.src}
            srcSet={photo.webp}
            sizes={PHOTO_SIZES}
            alt=''
            loading='lazy'
            decoding='async'
            className={`block size-full object-cover ${photoFitsWords ? 'lg:absolute lg:inset-0' : ''}`}
            style={photo.position ? { objectPosition: photo.position } : undefined}
          />
        </picture>
      </div>
      {/* The ticket's dashed line again, over the photo (whose part is positioned, so painted over
          the ticket's own outline), as About's group cards have it (21 Dec 2026, the user's report) */}
      <span aria-hidden='true' data-ticket-line='' className='stub-ticket-line' />
    </section>
  );
}

export default CallToAction;
