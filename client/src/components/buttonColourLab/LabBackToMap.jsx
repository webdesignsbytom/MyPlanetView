import React from 'react';
// Icons
import { FiArrowRight } from 'react-icons/fi';
// Utils
import { backToMapPicture } from '@/utils/layout/backToMapPhoto';
// Styles
import '@/styles/stubTicket.css';

// Dev server only: a copy of every page's banner back to the map (components/common/CallToAction.jsx,
// 21 Dec 2026), for the button colour lab. Its button does nothing here.

const PHOTO_SIZES = '(min-width: 1024px) 40vw, 100vw';
const NOTCH = 'absolute z-[2] size-5 rounded-full border border-atlas-gold atlas-leather';
const BUTTON = 'grid-flow-col gap-2 [--btn-size:1rem]';
const HEADING_ID = 'lab-back-to-map-heading';

function LabBackToMap() {
  const photo = backToMapPicture();
  return (
    <section aria-labelledby={HEADING_ID} className='stub-ticket relative grid w-full overflow-hidden lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]'>
      <div className='grid content-start'>
        <div className='grid justify-items-start gap-4 px-6 pb-5 pt-8 sm:px-10 sm:pt-10'>
          <p className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>Your travel map</p>
          <h2 id={HEADING_ID} className='text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
            Back to your map
          </h2>
        </div>
        <span aria-hidden='true' className='border-t-2 border-dashed border-atlas-gold-muted' />
        <div className='grid justify-items-start gap-5 px-6 pb-8 pt-5 sm:px-10 sm:pb-10'>
          <p className='max-w-prose leading-relaxed'>Your map is a click away: add the trip you have just come home from, or plan the next one.</p>
          <div className='grid w-full grid-cols-[minmax(0,auto)_auto] items-end justify-between gap-4'>
            <button type='button' className={`btn-atlas ${BUTTON}`}>
              <span>Open your map</span>
              <FiArrowRight aria-hidden='true' />
            </button>
            <span aria-hidden='true' className='atlas-barcode hidden h-9 w-16 sm:block' />
          </div>
        </div>
      </div>
      <div aria-hidden='true' className='relative order-first grid border-b-2 border-dashed border-atlas-gold-muted lg:order-none lg:border-b-0 lg:border-l-2'>
        <span className={`${NOTCH} -bottom-2.5 -left-2.5`} />
        <span className={`${NOTCH} -bottom-2.5 -right-2.5 lg:-left-2.5 lg:-top-2.5 lg:bottom-auto lg:right-auto`} />
        <picture className='block aspect-[2/1] bg-atlas-deep lg:aspect-auto'>
          <source type='image/avif' srcSet={photo.avif} sizes={PHOTO_SIZES} />
          <img
            src={photo.src}
            srcSet={photo.webp}
            sizes={PHOTO_SIZES}
            alt=''
            loading='lazy'
            decoding='async'
            className='block size-full object-cover'
            style={photo.position ? { objectPosition: photo.position } : undefined}
          />
        </picture>
      </div>
      <span aria-hidden='true' className='stub-ticket-line' />
    </section>
  );
}

export default LabBackToMap;
