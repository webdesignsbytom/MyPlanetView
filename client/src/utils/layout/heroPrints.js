// A page hero's prints (components/common/PrintsHero.jsx: the bucket list's, 16 Dec 2026, the
// user's design, and the FAQ's, 17 Dec 2026). Pure.

/**
 * One print's photo, `{ key, avif, webp, src }`: srcsets of its copies, narrowest first, and the
 * widest WebP. `files` is `{ <width>: [avif, webp] }`, the files' addresses by their width.
 */
export function printPicture(key, files) {
  const widths = Object.keys(files)
    .map(Number)
    .sort((a, b) => a - b);
  const srcSet = (kind) => widths.map((width) => `${files[width][kind]} ${width}w`).join(', ');
  return { key, avif: srcSet(0), webp: srcSet(1), src: files[widths.at(-1)][1] };
}
