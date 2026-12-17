import React from 'react';
// Icons
import { IoMap } from 'react-icons/io5';
// Components
import AppImage from '@/components/common/AppImage';
// Data
import { posterUrl } from '@/utils/map/posterData';

// A country poster from the public bucket: the 800px AVIF, or the WebP where a browser
// can't show AVIF. `poster` is an entry from posterData.js. Until it loads, the picture
// blurred; with `loadingStamp`, the loading stamp with a map in it over it too, on the
// slideshow's title cards alone (17 Dec 2026, the user's wish: not on the hover card, the
// country ticket, the full-screen poster, the celebration, the year in travel or the month
// pages).
function PosterImage({ poster, ratio, alt, className, imgClassName, loadingStamp = false }) {
  return (
    <AppImage
      src={posterUrl(poster.name, 'webp')}
      sources={[{ type: 'image/avif', srcSet: posterUrl(poster.name, 'avif') }]}
      ratio={ratio || poster.ratio}
      alt={alt}
      className={className}
      imgClassName={imgClassName}
      loadingIcon={loadingStamp ? <IoMap /> : null}
    />
  );
}

export default PosterImage;
