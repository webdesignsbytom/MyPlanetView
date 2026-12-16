import React from 'react';
// Icons
import { IoMap } from 'react-icons/io5';
// Components
import AppImage from '@/components/common/AppImage';
// Data
import { posterUrl } from '@/utils/map/posterData';

// A country poster from the public bucket: the 800px AVIF, or the WebP where a browser
// can't show AVIF. `poster` is an entry from posterData.js. Until it loads, the loading stamp
// with a map in it over the blurred picture (16 Dec 2026, the user's wish).
function PosterImage({ poster, ratio, alt, className, imgClassName }) {
  return (
    <AppImage
      src={posterUrl(poster.name, 'webp')}
      sources={[{ type: 'image/avif', srcSet: posterUrl(poster.name, 'avif') }]}
      ratio={ratio || poster.ratio}
      alt={alt}
      className={className}
      imgClassName={imgClassName}
      loadingIcon={<IoMap />}
    />
  );
}

export default PosterImage;
