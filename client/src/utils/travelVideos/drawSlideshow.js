// The photo slideshow as a video (job 8): a title card with the map, then the photos in the
// order taken, each filling the frame with a slow pan and zoom, its country and month over a
// dark wash at the foot, each country's travel poster before its photos (as the site's own
// slideshow puts a title card before each change of country), then the end card. Slides
// cross-fade. The site's mark is in the top corner of every photo. Its cards are the share
// card's new look (19 Dec 2026): cream paper, navy Gelasio, the watercolour map.
import { SHARE_CARD_ATLAS as A, SHARE_CARD_COLOURS as C, TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { countryName } from '@/utils/map/countries';
import { cleanCountryColours } from '@/utils/map/mapDesign';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { WORLD_VIEW } from '@/utils/shareCard/cardMapView';
import {
  CARD_MAP_LOOK,
  cardCanvas,
  cardMapBox,
  drawCardHeading,
  drawCardMap,
  drawCardPaper,
  drawCardSite,
  fittedText,
  loadFonts,
  roundedRectPath,
} from '@/utils/shareCard/drawShareCard';
import { VIDEO_LAYOUT, drawCornerMark, drawEndCard, drawPictureCover, easeOut, word } from './videoDrawing';
import { slideAt } from './videoRules';

// How long one slide takes to fade into the next
export const CROSS_FADE_SECONDS = 0.35;
// The poster on a country's card: 2:3, in the middle of the room under the title, its corners
// rounded as the map's
const POSTER_WIDTH = 620;
const POSTER_HEIGHT = 930;
const POSTER_RADIUS = 24;

/** A photo's month, as its caption says it: "June 2023" (none without a date). */
export function photoMonth(photo) {
  const value = photo?.takenAt;
  if (!value) return '';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? '' : date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });
}

/** How a photo slide moves, `p` (0 to 1) of the way: zooming in or out by turns, drifting one way or the other. */
export function panAndZoom(index, p) {
  const inward = index % 2 === 0;
  return {
    zoom: inward ? 1.04 + 0.1 * p : 1.14 - 0.1 * p,
    panX: (index % 4 < 2 ? 1 : -1) * (p * 2 - 1) * 0.6,
    panY: (index % 3 === 0 ? -1 : 1) * (p * 2 - 1) * 0.3,
  };
}

/**
 * Get a slideshow ready to draw. -> `{ draw(ctx, t) }`
 * @param {{ map, design, plan, pictures, posters }} scene `plan` from slideshowPlan; `pictures`
 *   each shown photo's loaded picture by its id; `posters` each country's poster by its code
 */
export async function slideshowPainter({ map, design = null, plan, pictures, posters = new Map(), layout = VIDEO_LAYOUT }) {
  await loadFonts();
  const middle = layout.width / 2;
  const photoCount = plan.photos.length;
  const countryCodes = [...new Set(plan.photos.map((p) => p.countryCode).filter(Boolean))];

  // The title card: the map with the photos' countries coloured in, and what's to come
  const intro = cardCanvas(layout);
  drawCardPaper(intro.ctx, layout);
  intro.ctx.textAlign = 'center';
  intro.ctx.textBaseline = 'alphabetic';
  drawCardHeading(intro.ctx, layout, 'My travels in photos', map.name);
  // The map and the words under it together in the middle of the room
  const introMap = { shownMap: WORLD_VIEW, marked: new Set(countryCodes) };
  const introTop = layout.contentTop + Math.max(0, (layout.contentBottom - layout.contentTop - (cardMapBox({ layout, top: 0, ...introMap }).height + 150)) / 2);
  const mapHeight = drawCardMap(intro.ctx, {
    layout,
    top: introTop,
    shownMap: WORLD_VIEW,
    marked: new Set(countryCodes),
    splitUk: Boolean(map.splitUk),
    colours: cleanCountryColours(design?.countries ?? null),
    look: CARD_MAP_LOOK,
  });
  intro.ctx.fillStyle = A.navy;
  const introWords = `${photoCount} ${word(photoCount, 'photo', 'photos')} from ${plan.countries} ${word(plan.countries, 'country', 'countries')}`;
  const introY = introTop + mapHeight + 120;
  fittedText(intro.ctx, introWords, { x: middle, y: introY, width: layout.width - 200, max: 76, min: 36, family: 'Gelasio', weight: '700' });
  drawCardSite(intro.ctx, layout);

  // The end card
  const end = cardCanvas(layout);
  drawEndCard(end.ctx, {
    kicker: 'My travels in photos',
    title: map.name,
    numbers: [
      { value: photoCount, label: word(photoCount, 'photo', 'photos') },
      { value: plan.countries, label: word(plan.countries, 'country', 'countries') },
    ],
    layout,
  });

  // Each country's card, made once: "Next stop" and its name over the rule, then its poster
  // (its pastel without one) in the middle of the room, rounded, in a fine gold edge
  const posterBox = {
    x: (layout.width - POSTER_WIDTH) / 2,
    y: layout.contentTop + Math.max(0, (layout.contentBottom - layout.contentTop - POSTER_HEIGHT) / 2),
    width: POSTER_WIDTH,
    height: POSTER_HEIGHT,
  };
  const titles = new Map();
  const titleCard = (code) => {
    if (!titles.has(code)) {
      const card = cardCanvas(layout);
      const c = card.ctx;
      drawCardPaper(c, layout);
      c.textAlign = 'center';
      c.textBaseline = 'alphabetic';
      drawCardHeading(c, layout, 'Next stop', countryName(code));
      const poster = posters.get(code);
      c.save();
      roundedRectPath(c, posterBox.x, posterBox.y, posterBox.width, posterBox.height, POSTER_RADIUS);
      c.clip();
      if (!poster || !drawPictureCover(c, poster, posterBox)) {
        c.fillStyle = C.visits[pastelNumberFor(code) - 1] ?? C.visits[0];
        c.fillRect(posterBox.x, posterBox.y, posterBox.width, posterBox.height);
      }
      c.restore();
      c.strokeStyle = A.gold;
      c.lineWidth = 3;
      roundedRectPath(c, posterBox.x, posterBox.y, posterBox.width, posterBox.height, POSTER_RADIUS);
      c.stroke();
      drawCardSite(c, layout);
      titles.set(code, card.canvas);
    }
    return titles.get(code);
  };

  // A photo across the frame, moving, with its country and month at the foot
  const photoIndex = new Map(plan.photos.map((photo, i) => [photo.id, i]));
  const drawPhoto = (ctx, slide, local) => {
    const frame = { x: 0, y: 0, width: layout.width, height: layout.height };
    ctx.fillStyle = V.photoBlack;
    ctx.fillRect(0, 0, layout.width, layout.height);
    const picture = pictures.get(slide.photo.id);
    if (picture) drawPictureCover(ctx, picture, frame, panAndZoom(photoIndex.get(slide.photo.id) ?? 0, slide.seconds ? local / slide.seconds : 0));
    const washTop = layout.height - layout.clearBottom - 330;
    const wash = ctx.createLinearGradient(0, washTop, 0, layout.height - layout.clearBottom);
    wash.addColorStop(0, V.clear);
    wash.addColorStop(1, V.wash);
    ctx.fillStyle = wash;
    ctx.fillRect(0, washTop, layout.width, layout.height - washTop);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = V.light;
    const place = slide.photo.countryCode ? countryName(slide.photo.countryCode) : '';
    const month = photoMonth(slide.photo);
    if (place) fittedText(ctx, place, { x: middle, y: layout.height - layout.clearBottom - 110, width: layout.width - 200, max: 72, min: 36, family: 'Gelasio', weight: '700' });
    if (month) fittedText(ctx, month, { x: middle, y: layout.height - layout.clearBottom - 50, width: layout.width - 200, max: 38, min: 24, family: 'Gelasio', weight: 'italic 400' });
    drawCornerMark(ctx, { onPhoto: true, layout });
  };

  const drawSlide = (ctx, slide, local) => {
    if (slide.kind === 'intro') ctx.drawImage(intro.canvas, 0, 0);
    else if (slide.kind === 'end') ctx.drawImage(end.canvas, 0, 0);
    else if (slide.kind === 'title') ctx.drawImage(titleCard(slide.countryCode), 0, 0);
    else drawPhoto(ctx, slide, local);
  };

  function draw(ctx, t) {
    const { slide, previous } = slideAt(plan.slides, t);
    const local = t - slide.at;
    if (previous && local < CROSS_FADE_SECONDS) {
      drawSlide(ctx, previous, previous.seconds);
      ctx.save();
      ctx.globalAlpha = easeOut(local / CROSS_FADE_SECONDS);
      drawSlide(ctx, slide, local);
      ctx.restore();
    } else {
      drawSlide(ctx, slide, local);
    }
  }

  return { draw };
}
