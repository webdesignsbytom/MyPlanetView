// Each scrapbook page as a picture to keep (25 Dec 2026, the user's wish: "each scrapbook page
// should be downloadable as a image"): the page open in the viewer, drawn as it's shown. The
// library (modern-screenshot) copies the page, its styles, fonts and pictures into an SVG and paints
// that, so the tape, masks and shadows come out as on screen; it's fetched only when a page is
// downloaded. A picture from another address needs that address to allow it (CORS), as the photos'
// buckets do for their downloads.
import { clamp } from '../functions/numbers.js';

// The file's name: the page's, in plain letters (scrapbook-historic-centre-of-lima.png)
export const pageImageName = (name) => {
  const slug = String(name || '')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
  return `scrapbook-${slug || 'page'}.png`;
};

// Sharp enough to print: at least twice the page's size on screen, up to three times for a phone's
// narrow page, aiming at 1,600 pixels across
export const pageImageScale = (width) => clamp(1600 / Math.max(width, 1), 2, 3);

// The card's grain and fibres are little SVGs drawn with a noise filter (styles/scrapbook.css
// --grain-dark, --grain-light, --fibres), which comes out solid black inside the page's SVG. While
// the page is drawn, each is set on it as a flat copy (a PNG of the same tile, near enough the
// same on screen), so every part of the page, its pseudo-elements too, takes the copy. The copy is
// a blob: address (a data: one, pasted into each style that uses it, made the drawing slow).
export const PAGE_TEXTURES = ['--grain-dark', '--grain-light', '--fibres'];

async function flatCopy(url) {
  const picture = new Image();
  picture.src = url;
  await picture.decode();
  const canvas = document.createElement('canvas');
  canvas.width = picture.naturalWidth || 1;
  canvas.height = picture.naturalHeight || 1;
  canvas.getContext('2d').drawImage(picture, 0, 0);
  const blob = await new Promise((resolve, reject) => canvas.toBlob((made) => (made ? resolve(made) : reject(new Error('No copy'))), 'image/png'));
  return URL.createObjectURL(blob);
}

// Sets the flat copies on `element`; returns a function putting the textures back
export async function flattenTextures(element) {
  const style = getComputedStyle(element);
  const set = [];
  const copies = [];
  await Promise.all(
    PAGE_TEXTURES.map(async (name) => {
      const url = style.getPropertyValue(name).trim().match(/^url\("(data:image\/svg\+xml[^"]*)"\)$/)?.[1];
      if (!url) return;
      try {
        const copy = await flatCopy(url);
        copies.push(copy);
        element.style.setProperty(name, `url("${copy}")`);
        set.push(name);
      } catch {
        // Left as it is: the picture has that texture black, the rest of it right
      }
    }),
  );
  return () => {
    set.forEach((name) => element.style.removeProperty(name));
    copies.forEach((copy) => URL.revokeObjectURL(copy));
  };
}

// A photo or poster in a <picture>: only its <img> is kept (the library copies the <img>'s picture
// in; a <source> beside it would point the copy back at the address, which the SVG can't load)
export const keepInPicture = (node) => node.nodeName !== 'SOURCE';

// Draws `element` (the page) and saves it as a PNG named after `name`
export async function downloadPageImage(element, name) {
  const { domToBlob } = await import('modern-screenshot');
  const putBack = await flattenTextures(element);
  let blob;
  try {
    blob = await domToBlob(element, { scale: pageImageScale(element.getBoundingClientRect().width), type: 'image/png', filter: keepInPicture });
  } finally {
    putBack();
  }
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = pageImageName(name);
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
}
