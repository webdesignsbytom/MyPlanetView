import React, { useCallback, useState } from 'react';
// Icons
import { FaLandmark } from 'react-icons/fa';
// Components
import PictureLoading from '@/components/common/PictureLoading';

/**
 * The day's landmark model, large. Until its picture has loaded, the site's loading stamp stands
 * in its place, a dashed ring turning round a landmark stamp (PictureLoading; 20 Dec 2026, the
 * user's wish: "a loading icon while the landmark model loads ... with a icon in the center"),
 * the picture keeping its room unseen; then the model pops in. If the picture can't load, the
 * stamp goes and its alt text shows.
 */
function DailyModelPicture({ model, alt }) {
  const [state, setState] = useState('loading');

  // A picture already in the browser's cache may be complete before React hears its load
  const pictureRef = useCallback((img) => {
    if (img?.complete && img.naturalWidth > 0) setState('loaded');
  }, []);

  const loading = state === 'loading';
  return (
    <span className='relative grid justify-items-center' data-daily-model-picture={state}>
      <img
        ref={pictureRef}
        src={model.images[320]}
        alt={alt}
        width={Math.round(320 * model.aspect)}
        height={320}
        decoding='async'
        draggable='false'
        onLoad={() => setState('loaded')}
        onError={() => setState('failed')}
        className={`h-56 w-auto max-w-full select-none object-contain sm:h-72 ${
          loading ? 'opacity-0' : state === 'loaded' ? 'motion-safe:animate-model-pop' : ''
        }`}
      />
      {loading ? <PictureLoading icon={<FaLandmark />} /> : null}
    </span>
  );
}

export default DailyModelPicture;
