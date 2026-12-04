// A link preview's picture as a PNG (docs/API.md "Link previews"): utils/previewPicture.js's SVG
// drawn by resvg (@resvg/resvg-js, loaded on first use, as the AWS SDK is), with the site's own
// fonts as TTFs (src/assets/fonts: Poppins, made from the client's own files, and the travel
// font; vercel.json includes them). About 50 ms a picture; the last few are kept, and the route
// lets Vercel's CDN keep each a day by its address, which changes with what it shows.
import { fileURLToPath } from 'node:url';
import { previewWords } from '../../utils/linkPreviews.js';
import { PICTURE_FONTS, previewSvg } from '../../utils/previewPicture.js';

const FONT_FILES = [
  fileURLToPath(new URL('../../assets/fonts/Poppins-Regular.ttf', import.meta.url)),
  fileURLToPath(new URL('../../assets/fonts/Poppins-SemiBold.ttf', import.meta.url)),
  fileURLToPath(new URL('../../assets/fonts/SFComicScript-Bold.ttf', import.meta.url)),
];
const KEPT = 40;
const pictures = new Map();
let renderer = null;

/** A preview's picture (services/previews/linkPreviews.js loadPreview's), keyed by `version`. */
export async function previewPng(preview, version) {
  const key = `${preview.kind}:${preview.id}:${version}`;
  if (pictures.has(key)) return pictures.get(key);
  renderer ??= import('@resvg/resvg-js');
  const { Resvg } = await renderer;
  const svg = previewSvg({ words: previewWords(preview.facts), highlight: preview.highlight });
  const png = new Resvg(svg, { font: { loadSystemFonts: false, fontFiles: FONT_FILES, defaultFontFamily: PICTURE_FONTS.text } }).render().asPng();
  pictures.set(key, png);
  if (pictures.size > KEPT) pictures.delete(pictures.keys().next().value);
  return png;
}
