import React from 'react';
// Icons
import { IoMap } from 'react-icons/io5';
// Components
import AppImage from '@/components/common/AppImage';
// Data
import { posterUrl } from '@/utils/map/posterData';

// A country poster from the public bucket: the 800px AVIF, or the WebP where a browser
// can't show AVIF. `poster` is an entry from posterData.js. Until it loads, the loading stamp
// with a map in it over the blurred picture (16 Dec 2026, the user's wish), unless
// `loadingStamp` is false: the hover card's poster has the blur alone (17 Dec 2026, the user's
// wish: the loading stamp is the photo album's, not the hover card's).
function PosterImage({ poster, ratio, alt, className, imgClassName, loadingStamp = true }) {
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
