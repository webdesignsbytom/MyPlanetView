import React from 'react';

/**
 * One of the icons in utils/data/svgIcons.js, drawn as react-icons draws its own: 1em square,
 * in the text's colour, decorative unless given a title. Other props (className, style,
 * aria-*) go on the <svg>. An icon with a `strokeWidth` is drawn as lines of that width with
 * round ends, not filled (the site bar's burger and cross, 20 Dec 2026).
 */
function SvgIcon({ icon, title, ...props }) {
  const line = icon.strokeWidth;
  return (
    <svg
      viewBox={icon.viewBox}
      fill={line ? 'none' : 'currentColor'}
      stroke='currentColor'
      strokeWidth={line ?? '0'}
      strokeLinecap={line ? 'round' : undefined}
      strokeLinejoin={line ? 'round' : undefined}
      height='1em'
      width='1em'
      aria-hidden={title ? undefined : 'true'}
      focusable='false'
      {...props}
    >
      {title ? <title>{title}</title> : null}
      {icon.paths.map((d) => (
        <path key={d} d={d} />
      ))}
    </svg>
  );
}

export default SvgIcon;
