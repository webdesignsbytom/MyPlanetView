import React from 'react';
// Data
import { postersFor, posterUrl } from '@/utils/map/posterData';
// Components
import AppImage from '@/components/common/AppImage';
import PosterPlaceholder from '@/components/map/PosterPlaceholder';

// The country's travel poster at the top of its page, loaded first (it's the largest thing
// on screen), or the "poster coming soon" card for a country without one. `className` is the
// picture's (a card's edge before the guides' new look, none on its print since)
function CountryPagePoster({ code, name, className = 'ticket-edge overflow-hidden rounded-lg' }) {
  const [poster] = postersFor(code);
  if (!poster) return <PosterPlaceholder countryName={name} />;

  return (
    <AppImage
      src={posterUrl(poster.name, 'webp')}
      sources={[{ type: 'image/avif', srcSet: posterUrl(poster.name, 'avif') }]}
      ratio={poster.ratio}
      alt={`Travel poster of ${name}`}
      priority
      className={className}
    />
  );
}

export default CountryPagePoster;
