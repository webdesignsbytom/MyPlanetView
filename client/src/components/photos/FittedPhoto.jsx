import React, { useLayoutEffect, useRef, useState } from 'react';

/**
 * A photo as big as it fits in its box (21 Dec 2026, the user's report: photos opened alone or
 * full screen "keep seeming to try to resize after loading … blurry or cropped or load a smaller
 * version over the top"). It fills its box (`size-full`), the picture inside it its own shape
 * (`object-contain`), so the box never changes size as it loads.
 *
 * While the screen-sized copy loads, its thumbnail (on screen in the gallery already, so in the
 * browser's cache) shows in its place, contained in the same box as the photo is, so the two are
 * one size and shape and the photo simply sharpens. Once the copy has loaded the thumbnail goes:
 * it never stays behind the photo, where one of another shape showed round it (the seeded
 * photos' were another crop until 21 Dec 2026), or under a photo with see-through parts.
 *
 * `sources`: the links to the copy to show, in order of preference (a gallery's link first, the
 * one it has loaded already, then a fresher one from the photo's own reply); a link that fails
 * moves on to the next, and the thumbnail is the last resort. `placeholder`: the thumbnail.
 * Anything else goes on the <img> (its alt, width and height, data-* and the rest).
 */
function FittedPhoto({ sources, placeholder = null, alt, className = '', onLoad, onError, ...rest }) {
  const links = [...new Set([...sources, placeholder].filter(Boolean))];
  const [failed, setFailed] = useState(() => new Set());
  const [loadedSrc, setLoadedSrc] = useState(null);
  const src = links.find((link) => !failed.has(link)) ?? links.at(-1) ?? null;
  const loaded = loadedSrc === src;

  const imgRef = useRef(null);
  // Already in the browser's cache (a neighbour fetched ahead, a link loaded before): it may be
  // complete before React can hear its load event
  useLayoutEffect(() => {
    const img = imgRef.current;
    if (img && src && img.getAttribute('src') === src && img.complete && img.naturalWidth > 0) setLoadedSrc(src);
  }, [src]);

  const showPlaceholder = Boolean(placeholder) && !loaded && src !== placeholder;

  return (
    <img
      ref={imgRef}
      src={src || undefined}
      alt={alt}
      style={showPlaceholder ? { backgroundImage: `url("${placeholder}")` } : undefined}
      className={`size-full min-h-0 min-w-0 bg-contain bg-center bg-no-repeat object-contain ${className}`}
      data-photo-loaded={loaded ? '' : undefined}
      onLoad={(e) => {
        setLoadedSrc(e.currentTarget.getAttribute('src'));
        onLoad?.(e);
      }}
      onError={(e) => {
        const broken = e.currentTarget.getAttribute('src');
        if (broken && broken !== links.at(-1)) setFailed((prev) => new Set(prev).add(broken));
        onError?.(e);
      }}
      {...rest}
    />
  );
}

export default FittedPhoto;
