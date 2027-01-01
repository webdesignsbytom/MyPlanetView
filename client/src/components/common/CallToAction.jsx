import React, { useEffect, useRef } from 'react';
// Utils
import { backToMapPicture } from '@/utils/layout/backToMapPhoto';
import { focusFrame } from '@/utils/layout/photoFocus';
// Components
import AppLink from './AppLink';
import PlaneArrow from './PlaneArrow';
// Styles
import '@/styles/stubTicket.css';

// The photo is the banner's whole width on a phone and a little under half of it from lg
const PHOTO_SIZES = '(min-width: 1024px) 40vw, 100vw';

// A punched notch where the perforation meets the ticket's edge, showing the page's ground (as
// common/StubTicket's): one at the perforation's left or top end, one at its right or bottom end;
// over the dashed line drawn across the photo (stub-ticket-line, z 1)
const NOTCH = 'absolute z-[2] size-5 rounded-full border border-atlas-gold atlas-navy';

// A button's words with the plane arrow after them, as components/common/ButtonLink draws it. On a phone
// the two buttons stack at one width: the words start at the left and the arrow sits at the right,
// with the same padding on both (btn-paper's own is narrower), so the words start at one point and
// the arrows line up (23 Dec 2026, the user's report). From sm the words keep to one line (25 Dec
// 2026, the user: "i need these buttons to fit on one line")
const BUTTON = 'grid-flow-col justify-between gap-2 [--btn-pad-x:1.75rem] [--btn-size:1rem] sm:whitespace-nowrap';
// The two buttons: stacked at one width on a phone; from sm side by side where both fit, else
// stacked again (the user, the same day: "the buttons might have to be in two rows"), as many
// columns as 15.25rem ones fit (the longest label's width, "Start your free map", so two never
// spill out), the empty ones folded away, each as wide as its words or that
const BUTTONS = 'grid gap-3 sm:w-full sm:grid-cols-[repeat(auto-fit,minmax(15.25rem,max-content))]';
const withArrow = (label) => (
  <>
    <span>{label}</span>
    <PlaneArrow />
  </>
);

// The kicker over the title, unless a banner says otherwise
export const CTA_KICKER = 'Your travel map';

// From lg, where the photo has its own part beside the words
const LG_UP = '(min-width: 1024px)';
const UNFOCUSED = { width: '', height: '', left: '', top: '', maxWidth: '' };

/**
 * `photoFocus` with `photoFitsWords`: from lg, draws the photo zoomed in on its focus (utils/
 * layout/photoFocus.js) whenever its part changes size, as the words' height sets that part's
 * shape; below lg, the photo as before. Marks the photo `data-photo-focused` while zoomed.
 */
function usePhotoFocus(pictureRef, imgRef, focus) {
  useEffect(() => {
    const picture = pictureRef.current;
    const img = imgRef.current;
    if (!focus || !picture || !img || typeof ResizeObserver === 'undefined' || !window.matchMedia) return undefined;
    const wide = window.matchMedia(LG_UP);
    const draw = () => {
      const frame = wide.matches ? focusFrame({ width: picture.clientWidth, height: picture.clientHeight }, focus.aspect, focus) : null;
      Object.assign(img.style, frame ? { width: `${frame.width}px`, height: `${frame.height}px`, left: `${frame.left}px`, top: `${frame.top}px`, maxWidth: 'none' } : UNFOCUSED);
      img.toggleAttribute('data-photo-focused', Boolean(frame));
    };
    const observer = new ResizeObserver(draw);
    observer.observe(picture);
    return () => {
      observer.disconnect();
      Object.assign(img.style, UNFOCUSED);
      img.removeAttribute('data-photo-focused');
    };
  }, [pictureRef, imgRef, focus]);
}

/**
 * A page's closing banner (20 Dec 2026, the user's wish: the Pricing page's "photo on the right",
 * "for all the back to map ctas on every page", in "the same style of this choose your travel class
 * container", with "a image of a map"): About's banner to the plans' ticket (styles/stubTicket.css,
 * navy in light mode and cream in dark). Its kicker and h2, a dashed line under them running across
 * to the photo's part, then its words, the burgundy button (`link`, AppLink's own props: to, label,
 * description) and a quieter second one (`secondLink`, the FAQ's "Compare plans"); from sm a
 * barcode at the top's right, beside the kicker (25 Dec 2026, the user: "i need these buttons to fit
 * on one line, start by moving the barcode into the top part"). The photo (`picture`, `{ avif, webp, src, position }` srcsets; a compass on an old map
 * unless given another, utils/layout/backToMapPhoto.js) fills its own part on the right from lg, out
 * to the ticket's edge, behind a dashed perforation punched at both ends; on a phone it comes first,
 * across the top, the perforation under it. Used by every page's banner back to the map (About, the
 * FAQ, the country guides and their index, the month pages, the daily landmark, a trip's page), the
 * Pricing page's (Ha Long Bay) and About's banner to the plans (`name` 'about-plans', its marks
 * `data-about-plans…`; the airport).
 * `photoFitsWords`: from lg the photo is cropped to the words' height instead of setting the
 * banner's own, so a tall photo leaves no empty room under the buttons (24 Dec 2026, the user's
 * report on the home page's "Your map is free"; `data-photo-fits`).
 * `photoFocus` (`{ aspect, x, y, width, height }`, with `photoFitsWords`): the part of the photo
 * that matters, drawn big from lg (usePhotoFocus above).
 */
function CallToAction({ headingId, kicker = CTA_KICKER, title, text, link, secondLink = null, picture = null, name = 'call-to-action', photoFitsWords = false, photoFocus = null }) {
  const photo = picture || backToMapPicture();
  const pictureRef = useRef(null);
  const imgRef = useRef(null);
  usePhotoFocus(pictureRef, imgRef, photoFitsWords ? photoFocus : null);
  return (
    <section
      aria-labelledby={headingId}
      {...{ [`data-${name}`]: '' }}
      className='stub-ticket relative grid w-full overflow-hidden lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]'
    >
      <div className='grid content-start'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-4 px-6 pb-5 pt-8 sm:px-10 sm:pt-10'>
          <div className='grid justify-items-start gap-4'>
            <p data-cta-kicker='' className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{kicker}</p>
            <h2 id={headingId} className='text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
              {title}
            </h2>
          </div>
          {/* At the top's right, so the buttons have their row; none on a phone, where the title
              needs the width */}
          <span aria-hidden='true' data-barcode='' className='atlas-barcode hidden h-9 w-16 sm:block' />
        </div>
        {/* Under the title, across to the perforation down the card */}
        <span aria-hidden='true' {...{ [`data-${name}-line`]: 'across' }} className='border-t-2 border-dashed border-atlas-gold-muted' />
        <div className='grid justify-items-start gap-5 px-6 pb-8 pt-5 sm:px-10 sm:pb-10'>
          <p data-cta-text='' className='max-w-prose leading-relaxed'>{text}</p>
          {secondLink ? (
            <div data-cta-buttons='' className={BUTTONS}>
              <AppLink {...link} label={withArrow(link.label)} className={`btn-atlas ${BUTTON}`} />
              <AppLink {...secondLink} label={withArrow(secondLink.label)} className={`btn-paper ${BUTTON}`} />
            </div>
          ) : (
            <AppLink {...link} label={withArrow(link.label)} className={`btn-atlas ${BUTTON}`} />
          )}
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
          ref={pictureRef}
          {...{ [`data-${name}-photo`]: photo.key || '' }}
          data-photo-fits={photoFitsWords || undefined}
          className={`block aspect-[2/1] bg-atlas-deep lg:aspect-auto ${photoFitsWords ? 'lg:relative lg:overflow-hidden' : ''}`}
        >
          <source type='image/avif' srcSet={photo.avif} sizes={PHOTO_SIZES} />
          <img
            ref={imgRef}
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
