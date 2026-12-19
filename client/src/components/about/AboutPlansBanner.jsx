import React from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutPlans } from '@/utils/data/aboutData';
import { plansPicture } from '@/utils/about/aboutPictures';
// Components
import ButtonLink from '@/components/common/ButtonLink';
// Styles
import '@/styles/stubTicket.css';

// The photo is the banner's whole width on a phone and a little under half of it from lg
const PHOTO_SIZES = '(min-width: 1024px) 40vw, 100vw';

// A punched notch where the perforation meets the ticket's edge, showing the page's ground (as
// common/StubTicket's): one at the perforation's left or top end, one at its right or bottom end
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * The banner to the plans (19 Dec 2026, the user's wish: "a cta to the pricing page that looks
 * cool like this start your map example"). Since 20 Dec 2026 (the user's wish: "make it match the
 * style more") a ticket, as "What you can keep" and "Who it is for" above it (styles/stubTicket.css,
 * navy in light mode and cream in dark), laid out as Vs mode's and the Pricing page's ticket
 * banners: its kicker and h2, a dashed line under them running across to the photo's part, then
 * its words, the burgundy button and (from sm) a barcode. The photo (a traveller at an airport's departure
 * boards, utils/about/aboutPictures.js; its licence asks for no credit) is a print in its own part
 * on the right from lg, behind a dashed perforation punched at both ends; on a phone it comes
 * first, across the top, the perforation under it. After "Who it is for", as the plans follow from
 * the kind of map.
 */
function AboutPlansBanner() {
  const picture = plansPicture();
  return (
    <section aria-labelledby='about-plans-title' data-about-plans='' className='stub-ticket relative grid overflow-hidden lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]'>
      <div className='grid content-start'>
        <div className='grid justify-items-start gap-4 px-6 pb-5 pt-8 sm:px-10 sm:pt-10'>
          <p className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{aboutPlans.kicker}</p>
          <h2 id='about-plans-title' className='text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
            {aboutPlans.title}
          </h2>
        </div>
        {/* Under the title, across to the perforation down the card */}
        <span aria-hidden='true' data-about-plans-line='across' className='border-t-2 border-dashed border-atlas-gold-muted' />
        <div className='grid justify-items-start gap-5 px-6 pb-8 pt-5 sm:px-10 sm:pb-10'>
          <p className='max-w-prose leading-relaxed'>{aboutPlans.text}</p>
          <div className='grid w-full grid-cols-[auto_auto] items-end justify-between gap-4'>
            <ButtonLink to={PRICING_PAGE_URL}>{aboutPlans.link}</ButtonLink>
            {/* None on a phone, where the button needs the row */}
            <span aria-hidden='true' data-barcode='' className='atlas-barcode hidden h-9 w-16 sm:block' />
          </div>
        </div>
      </div>
      {/* The photo's own part: the perforation down its left from lg (under it on a phone, where
          it comes first), punched at both ends. The photo reaches the ticket's dashed line and the
          perforation, with no frame (20 Dec 2026, the user's wish): 7px is the line's place inside
          the padding (styles/stubTicket.css: 8px in from the 1px edge), its outer corners the
          line's curve */}
      <div
        aria-hidden='true'
        data-about-plans-line='down'
        className='relative order-first grid border-b-2 border-dashed border-atlas-gold-muted px-1.75 pt-1.75 lg:order-none lg:border-b-0 lg:border-l-2 lg:py-1.75 lg:pl-0'
      >
        <span className={`${NOTCH} -bottom-2.5 -left-2.5`} />
        <span className={`${NOTCH} -bottom-2.5 -right-2.5 lg:-left-2.5 lg:-top-2.5 lg:bottom-auto lg:right-auto`} />
        <picture data-about-plans-photo='' className='block aspect-[2/1] overflow-hidden rounded-t-lg bg-atlas-deep lg:aspect-auto lg:rounded-none lg:rounded-r-lg'>
          <source type='image/avif' srcSet={picture.avif} sizes={PHOTO_SIZES} />
          <img
            src={picture.src}
            srcSet={picture.webp}
            sizes={PHOTO_SIZES}
            alt=''
            loading='lazy'
            decoding='async'
            className='block size-full object-cover object-[50%_35%]'
          />
        </picture>
      </div>
    </section>
  );
}

export default AboutPlansBanner;
