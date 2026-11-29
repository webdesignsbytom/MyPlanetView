import React from 'react';
import { Link as HeadLink } from 'react-head';
// Imported directly: the home page is eager (made by images/src/tools/home-hero.mjs)
import heroAvif from '@/assets/home/hero-1683.avif';
import heroWebp from '@/assets/home/hero-1683.webp';

// The picture's own size
const HERO_WIDTH = 1683;
const HERO_HEIGHT = 935;

/**
 * The picture behind the home page's hero: the user's travel collage (the draft's background
 * picture 19, "Travel collage with tram, mountains, and cove"; 29 Nov 2026, the user's choice),
 * covering the hero from its left-hand side. Decorative, and the page's largest paint, so it's
 * preloaded and fetched first. One size: the hero draws it far wider than a phone's screen (it
 * covers the stacked introduction and globe), so every screen takes the same file.
 * `picture` ({ id, src }) shows another instead (the dev page's picture to try), not preloaded.
 */
export default function HomeHeroPicture({ picture = null }) {
  if (picture) {
    return <img className='hero-picture' src={picture.src} alt='' decoding='async' data-hero-picture={picture.id} />;
  }
  return (
    <>
      <HeadLink rel='preload' as='image' href={heroAvif} type='image/avif' fetchPriority='high' />
      <picture>
        <source type='image/avif' srcSet={heroAvif} />
        <img
          className='hero-picture'
          src={heroWebp}
          alt=''
          width={HERO_WIDTH}
          height={HERO_HEIGHT}
          fetchPriority='high'
          decoding='async'
          data-hero-picture='home'
        />
      </picture>
    </>
  );
}
