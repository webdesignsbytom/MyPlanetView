// What a postcard is drawn from (26 Nov 2026; docs/SITE-DESIGN.md "Postcards"): the art the site
// already has. Its front (27 Nov 2026, the user's wish: "a photo that covers the postcard ... a
// cool city photo, or a wilderness photo, or a famous landmark photo") is one photo across the
// whole card: the sender's own; else the chosen landmark's photo (a city, the wilderness or a
// landmark), its full-size copy where there is one (postcardPhotos.js), its small one otherwise;
// else the place's travel poster; else its outline on the sea. Under the big letters, the
// landmark's name. The stamp on the back is the decorative postage stamp picked for the place
// (postcardStamp.js; 25 Dec 2026, the user: "replace any stamps on the site with these"; it was
// a 3D model). Only the postcard's own code imports this, so its lists stay out of the map's
// first load.
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { postersFor, posterUrl } from '@/utils/map/posterData';
import { landmarkPhotoInfo } from '@/utils/map/landmarkPhotoInfo';
import { mediaUrlFrom } from '@/utils/media/mediaUrl';
import { bestCountryOutline, countryOutline, preloadOutlineDetail } from '@/utils/map/countryOutline';
import { countryOf } from '@/utils/map/ukNations';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { SHARE_CARD_COLOURS } from '@/utils/constants/brandColours';
import { postcardStamp } from './postcardStamp';
import { shownKind } from './postcardRules';
import { POSTCARD_PHOTOS } from './postcardPhotos';

import { forCanvas } from '@/utils/media/canvasUrl';

/** The place's main poster (a UK nation's or a region's, else its country's), or null. */
export function placePoster(code) {
  const [poster] = postersFor(code).length ? postersFor(code) : postersFor(countryOf(code));
  if (!poster) return null;
  const [w, h] = String(poster.ratio).split('/').map(Number);
  return { url: forCanvas(posterUrl(poster.name, 'webp')), ratio: w && h ? w / h : 2 / 3 };
}

// The place whose outline a card draws: its own, else its country's
const outlinePlace = (code) => (countryOutline(code) ? code : countryOf(code));

/**
 * The place's outline as the map draws it (its country's when it has none of its own), or null:
 * a small place's detailed one once fetched (17 Dec 2026, the user's report: Bali was a jagged
 * polygon drawn big; withDetailedOutline fetches it).
 */
export const placeOutline = (code) => bestCountryOutline(outlinePlace(code));


/** A landmark's full-size postcard photo (1200 × 800, the public bucket's postcardPhotos/), or null. */
export const postcardPhotoUrl = (slug) => (POSTCARD_PHOTOS[slug] ? forCanvas(mediaUrlFrom({ objectKey: `postcardPhotos/${slug}-1200.webp` })) : null);

/** What a landmark's photo is of: 'c' a city, 'w' the wilderness, 'l' a landmark; null with no postcard photo. */
export const postcardPhotoGroup = (slug) => POSTCARD_PHOTOS[slug] ?? null;

/**
 * The art a card is drawn from. `card` is the server's view (`kind`, `countryCode`, `landmark`,
 * `pictureUrl`); `photos` the landmark photos' credits (useLandmarkPhotos), or null before they
 * arrive. -> `{ kind, placeName, subtitle, cover: { url, isPoster } | null, poster, outline,
 * colour, postage, credit }` (`postage` the stamp, postcardStamp.js's)
 */
export function postcardArt(card, photos = null) {
  const code = card.countryCode;
  const kind = shownKind({ kind: card.kind, landmark: card.landmark, hasPicture: Boolean(card.pictureUrl) });
  const landmark = kind === 'PHOTO' ? null : card.landmark || null;
  const info = landmark ? landmarkPhotoInfo(photos, landmark.slug) : null;
  const big = landmark ? postcardPhotoUrl(landmark.slug) : null;
  const poster = placePoster(code);
  let cover = null;
  if (kind === 'PHOTO') cover = { url: card.pictureUrl, isPoster: false };
  else if (big) cover = { url: big, isPoster: false };
  else if (info) cover = { url: forCanvas(info.webp), isPoster: false };
  else if (poster) cover = { url: poster.url, isPoster: true };
  return {
    kind,
    placeName: COUNTRY_BY_CODE[code]?.name ?? code,
    subtitle: landmark?.name ?? null,
    cover,
    poster,
    outline: placeOutline(code),
    // The place's pastel on the map (its country's for a nation without its own)
    colour: SHARE_CARD_COLOURS.visits[pastelNumberFor(code) - 1] ?? SHARE_CARD_COLOURS.visits[0],
    postage: postcardStamp(code),
    // The landmark's photographer, when their photo is on the front
    credit: landmark && info && (big || cover?.url === forCanvas(info.webp)) ? `Photo: ${info.author}, ${info.licence}` : null,
  };
}

/**
 * Whether a card with this art and its loaded pictures (drawPostcard.js loadPostcardImages) draws
 * its place's outline: its front with no picture (its stamp is a drawn scene, never the
 * outline). Every place has a photo or poster, so only when it couldn't be fetched (offline, or a
 * bucket a network blocks).
 */
export const drawsOutline = (art, images) => !images?.cover;

/**
 * The art, with a small place's detailed outline fetched first when the card draws its outline
 * (drawsOutline; 17 Dec 2026, the user's report: Bali was a jagged polygon drawn big). Never
 * fails over the outline: offline, it's the usual one.
 */
export async function withDetailedOutline(card, art, images) {
  if (!drawsOutline(art, images)) return art;
  await preloadOutlineDetail(outlinePlace(card.countryCode));
  return { ...art, outline: placeOutline(card.countryCode) };
}
