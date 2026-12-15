import React from 'react';
import { Link } from 'react-router-dom';
// Imported directly: the FAQ page is eager (made by images/src/tools/faq-pictures.mjs)
import worldMapAvif480 from '@/assets/faq/world-map-480.avif';
import worldMapAvif960 from '@/assets/faq/world-map-960.avif';
import worldMapWebp480 from '@/assets/faq/world-map-480.webp';
import worldMapWebp960 from '@/assets/faq/world-map-960.webp';
import passportAvif480 from '@/assets/faq/passport-480.avif';
import passportAvif960 from '@/assets/faq/passport-960.avif';
import passportWebp480 from '@/assets/faq/passport-480.webp';
import passportWebp960 from '@/assets/faq/passport-960.webp';
import countryMapAvif480 from '@/assets/faq/country-map-480.avif';
import countryMapAvif960 from '@/assets/faq/country-map-960.avif';
import countryMapWebp480 from '@/assets/faq/country-map-480.webp';
import countryMapWebp960 from '@/assets/faq/country-map-960.webp';

// Three across from sm (the column is 72rem at most), one under another on phones
const SIZES = '(min-width: 1152px) 23rem, (min-width: 640px) 31vw, 92vw';

// Each picture with the question it opens
const FAQ_PICTURES = [
  {
    name: 'world-map',
    title: 'Your map of the world',
    alt: 'Europe on a travel map, each country visited marked with a star sticker and joined to the next by a red string.',
    faqId: 'faq-who-can-see-my-map',
    avif: [worldMapAvif480, worldMapAvif960],
    webp: [worldMapWebp480, worldMapWebp960],
  },
  {
    name: 'passport',
    title: 'Passport stamps',
    alt: 'A passport open at France: its entry stamp, and stamps for the Eiffel Tower, the banks of the Seine and Mont-Saint-Michel.',
    faqId: 'faq-landmarks',
    avif: [passportAvif480, passportAvif960],
    webp: [passportWebp480, passportWebp960],
  },
  {
    name: 'country-map',
    title: 'A map of each country',
    alt: 'The United States on a map of its own, every state coloured in, with little 3D models of its landmarks on them.',
    faqId: 'faq-what-can-i-keep',
    avif: [countryMapAvif480, countryMapAvif960],
    webp: [countryMapWebp480, countryMapWebp960],
  },
];

const srcSet = ([small, large]) => `${small} 480w, ${large} 960w`;

/**
 * Three pictures of the map under the FAQ's title (3 Dec 2026, the user's wishes: "landscape
 * images, just one line of text, images that fit the container, 3 images max"; then "even more
 * landscape", the passport open on both pages with the page round it): Europe on the world map,
 * the passport open at France and the United States on its own map. Each card is one link to the question it
 * answers, the 2:1 picture filling it edge to edge with its title on one line under it.
 * Crops of mock mode with the menus put away (images/src/tools/faq-pictures.mjs). Lazy: on a
 * phone they're below the title, and none is the page's largest paint.
 */
function FaqPictures() {
  return (
    <section aria-labelledby='faq-pictures-title' className='grid min-w-0 pb-2 sm:pb-4' data-faq-pictures=''>
      <h2 id='faq-pictures-title' className='sr-only'>
        A look at the map
      </h2>
      <ul className='grid gap-4 sm:grid-cols-3 lg:gap-6'>
        {FAQ_PICTURES.map((picture) => (
          <li key={picture.name} className='grid min-w-0' data-faq-picture={picture.name}>
            <Link
              to={`#${picture.faqId}`}
              aria-labelledby={`faq-picture-${picture.name}`}
              className='group grid overflow-hidden rounded-2xl border border-atlas-gold bg-atlas-panel shadow-lift-sm transition hover:border-atlas-gold-bright [&:focus-visible:not([data-pointer-focus])]:border-atlas-gold-bright'
            >
              <picture>
                <source type='image/avif' srcSet={srcSet(picture.avif)} sizes={SIZES} />
                <img
                  src={picture.webp[0]}
                  srcSet={srcSet(picture.webp)}
                  sizes={SIZES}
                  width={480}
                  height={240}
                  alt={picture.alt}
                  loading='lazy'
                  decoding='async'
                  className='block aspect-[2/1] h-auto w-full object-cover'
                />
              </picture>
              <span
                id={`faq-picture-${picture.name}`}
                className='truncate border-t border-atlas-gold-muted px-4 py-3 text-center text-base font-semibold text-atlas-title group-hover:text-atlas-gold-bright'
              >
                {picture.title}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default FaqPictures;
