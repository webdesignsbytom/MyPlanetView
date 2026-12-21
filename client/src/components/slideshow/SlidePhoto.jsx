import React, { useState } from 'react';

// The photo fades in, unless the viewer asked for less motion: then it simply cuts to the next.
// Once it shows it never changes size (21 Dec 2026, the user's report: photos "keep seeming to try
// to resize after loading … cropped": it drifted 4% closer over nine seconds, its edges going past
// the stage's)
const FADE = { transition: 'opacity 600ms ease-out' };

/**
 * One photo of a slideshow, as large as the stage allows, its own shape (it fills the stage, the
 * picture contained in it, as the photo viewer's: 21 Dec 2026), with no frame round it (19 Dec
 * 2026, the user's wish: it had a cream photo border). Its shadow is a drop shadow, which follows
 * the picture itself, not the stage-sized box round it.
 * `onReady` runs once it has loaded (or failed), so its time on screen starts then.
 * Keyed by the photo by its parent, so each photo starts from its own fade.
 */
function SlidePhoto({ photo, alt, reducedMotion, onReady }) {
  const [loaded, setLoaded] = useState(false);
  const done = () => {
    setLoaded(true);
    onReady(photo.id);
  };
  const motion = !reducedMotion;

  return (
    <img
      src={photo.displayUrl || photo.thumbUrl}
      alt={alt}
      width={photo.width || undefined}
      height={photo.height || undefined}
      decoding='async'
      draggable={false}
      onLoad={done}
      onError={done}
      // Already in the cache (it was preloaded): no load event may come
      ref={(node) => {
        if (node?.complete && node.naturalWidth > 0 && !loaded) done();
      }}
      style={motion ? FADE : undefined}
      className={`size-full min-h-0 min-w-0 select-none object-contain drop-shadow-[0_12px_16px_var(--atlas-shadow)] ${
        loaded || !motion ? 'opacity-100' : 'opacity-0'
      }`}
      data-slide-picture=''
    />
  );
}

export default SlidePhoto;
