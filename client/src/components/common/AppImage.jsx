import React, { useState, useMemo, useId } from 'react';
import AppAnchor from './AppAnchor';
import PictureLoading from './PictureLoading';

// Accessible image with ratio box, lazy load and fallback

// A picture's look until it has loaded, but for one asked for first: blurred, faded and pulsing
// (the design lab's loading section, /dev/design-lab, shows it too)
export const PICTURE_LOADING_CLASS = 'blur-sm opacity-80 animate-pulse';

export default function AppImage({
  src,
  alt,
  ratio,                  // "3/2", "16/9", "9/16", etc.
  width,
  height,
  sizes,
  srcSet,
  sources = [],
  loading,
  decoding = 'async',
  priority = false,
  fetchPriority,
  className = '',
  imgClassName = '',
  style,
  caption,
  figure = false,
  linkTo,
  target,
  rel,
  fallbackSrc,
  onLoad,
  onError,
  referrerPolicy = 'no-referrer',
  draggable = false,
  // An icon for the loading stamp drawn over the picture until it loads (PictureLoading; the
  // country posters' map, 16 Dec 2026); none, the blur alone
  loadingIcon = null,
}) {
  // A picture asked for first (priority, or fetchPriority high: the page's largest) is drawn plainly
  // from the start: a pre-rendered page shows it as it arrives, not blurred and pulsing until the
  // scripts run (the SEO playbook's 6.22; the SEO review of 26 Dec 2026, section 6: the guides'
  // posters were saved that way)
  const startsShown = priority || fetchPriority === 'high';
  const [loaded, setLoaded] = useState(startsShown);
  const [hadError, setHadError] = useState(false);

  // `alt=''` marks a decorative image (a poster beside its country's name): only a missing
  // alt is a mistake (19 Nov 2026, the audit: decorative posters logged this 126 times a visit)
  if (import.meta.env.DEV) {
    if (alt === undefined || alt === null) {
      console.warn('[AppImage] `alt` is required (`alt=""` for a decorative image):', src);
    }
  }

  const finalLoading = priority ? 'eager' : (loading || 'lazy');
  const finalFetchPriority = priority ? 'high' : (fetchPriority || undefined);
  const displaySrc = hadError && fallbackSrc ? fallbackSrc : src;

  // Aspect ratio for the wrapper element (prevents CLS)
  const aspectStyle = ratio
    ? { aspectRatio: ratio.replace(':', '/') }
    : (width && height ? { aspectRatio: `${width} / ${height}` } : {});

  const figcapId = useId();
  const hasCaption = Boolean(caption);
  const wrapperIsFigure = figure || hasCaption;

  const Picture = useMemo(() => {
    const imgProps = {
      src: displaySrc,
      alt,
      decoding,
      draggable,
      referrerPolicy,
      loading: finalLoading,
      ...(sizes ? { sizes } : {}),
      ...(srcSet ? { srcSet } : {}),
      // fetchPriority (if set)
      ...(finalFetchPriority ? { fetchPriority: finalFetchPriority } : {}),
      ...(hasCaption ? { 'aria-describedby': figcapId } : {}),
      className: [
        'block w-full h-auto',
        loaded || hadError ? 'blur-0 opacity-100' : PICTURE_LOADING_CLASS,
        imgClassName || '',
      ].join(' ').trim(),
      onLoad: (e) => { setLoaded(true); onLoad && onLoad(e); },
      // Already in the cache (pre-rendered page, back navigation): no blur frame
      ref: (node) => { if (node?.complete && node.naturalWidth > 0) setLoaded(true); },
      onError: (e) => { if (!hadError && fallbackSrc) setHadError(true); else setHadError(true); onError && onError(e); },
    };

    // Explicit width/height (Lighthouse)
    if (width)  imgProps.width = width;
    if (height) imgProps.height = height;

    const Img = <img {...imgProps} />;

    if (!sources || sources.length === 0) return Img;

    return (
      <picture>
        {sources.map((s, idx) => (
          <source
            key={idx}
            {...(s.type ? { type: s.type } : {})}
            {...(s.media ? { media: s.media } : {})}
            {...(s.sizes ? { sizes: s.sizes } : {})}
            {...(s.srcSet ? { srcSet: s.srcSet } : {})}
          />
        ))}
        {Img}
      </picture>
    );
  }, [
    sources,
    displaySrc,
    alt,
    sizes,
    srcSet,
    finalLoading,
    decoding,
    finalFetchPriority,
    imgClassName,
    loaded,
    hadError,
    fallbackSrc,
    onLoad,
    onError,
    referrerPolicy,
    draggable,
    width,
    height,
    hasCaption,
    figcapId,
  ]);

  const WrapperTag = wrapperIsFigure ? 'figure' : 'div';

  const Wrapped = (
    <WrapperTag className={loadingIcon ? `relative ${className}` : className} style={{ ...style, ...aspectStyle }}>
      {Picture}
      {loadingIcon && !loaded && !hadError ? <PictureLoading icon={loadingIcon} /> : null}
      {hasCaption ? (
        <figcaption id={figcapId} className="text-sm leading-snug pt-2">
          {caption}
        </figcaption>
      ) : null}
    </WrapperTag>
  );

  if (linkTo) {
    return (
      <AppAnchor href={linkTo} target={target} rel={rel} className="block">
        {Wrapped}
      </AppAnchor>
    );
  }

  return Wrapped;
}
