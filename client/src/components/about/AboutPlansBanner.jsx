import React from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutPlans } from '@/utils/data/aboutData';
import { plansPicture } from '@/utils/about/aboutPictures';
// Components
import ButtonLink from '@/components/common/ButtonLink';

// The photo is the banner's whole width on a phone and about two thirds of it from lg
const PHOTO_SIZES = '(min-width: 1024px) 50vw, 100vw';

/**
 * The banner to the plans (19 Dec 2026, the user's wish: "a cta to the pricing page that looks
 * cool like this start your map example", a navy banner with a hiker on a peak at sunset on its
 * right): the photo (utils/about/aboutPictures.js, CC0, so no credit line) fading into the navy,
 * the words and the burgundy button on the navy to its left from lg; on a phone the photo across
 * the top, fading into the navy the words sit on. Navy in both modes, as the site bar is
 * (data-keep-navy). After "Who it is for", as the plans follow from the kind of map.
 */
function AboutPlansBanner() {
  const picture = plansPicture();
  return (
    <section
      aria-labelledby='about-plans-title'
      data-about-plans=''
      data-keep-navy=''
      className='about-banner relative isolate grid overflow-hidden rounded-2xl lg:min-h-[22rem] lg:content-center'
    >
      <picture
        aria-hidden='true'
        data-about-plans-photo=''
        className='about-banner-photo block aspect-[2/1] lg:absolute lg:inset-y-0 lg:right-0 lg:-z-10 lg:aspect-auto lg:w-[68%]'
      >
        <source type='image/avif' srcSet={picture.avif} sizes={PHOTO_SIZES} />
        <img
          src={picture.src}
          srcSet={picture.webp}
          sizes={PHOTO_SIZES}
          alt=''
          loading='lazy'
          decoding='async'
          className='block size-full object-cover object-[50%_55%]'
        />
      </picture>
      <div className='grid justify-items-start gap-4 px-6 pb-8 sm:px-10 sm:pb-10 lg:max-w-[34rem] lg:py-12 lg:pl-14'>
        <p className='text-sm font-bold uppercase tracking-[0.2em] text-(--atlas-gold)'>{aboutPlans.kicker}</p>
        <h2 id='about-plans-title' className='text-3xl font-bold leading-tight text-(--atlas-title) sm:text-4xl'>
          {aboutPlans.title}
        </h2>
        <p className='leading-relaxed text-(--atlas-cream)'>{aboutPlans.text}</p>
        <ButtonLink to={PRICING_PAGE_URL}>{aboutPlans.link}</ButtonLink>
      </div>
    </section>
  );
}

export default AboutPlansBanner;
