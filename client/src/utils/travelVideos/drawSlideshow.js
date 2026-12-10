// The photo slideshow as a video (job 8): a title card with the map, then the photos in the
// order taken, each filling the frame with a slow pan and zoom, its country and month over a
// dark wash at the foot, each country's travel poster before its photos (as the site's own
// slideshow puts a title card before each change of country), then the end card. Slides
// cross-fade. The site's mark is in the top corner of every photo.
import { SHARE_CARD_COLOURS as C, TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { countryName } from '@/utils/map/countries';
import { cleanCountryColours } from '@/utils/map/mapDesign';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { WORLD_VIEW } from '@/utils/shareCard/cardMapView';
import { cardCanvas, drawCardFrame, drawCardMap, drawKicker, drawSiteStrip, drawTitle, fittedText, loadFonts } from '@/utils/shareCard/drawShareCard';
import { VIDEO_LAYOUT, drawCornerMark, drawEndCard, drawPictureCover, easeOut, word } from './videoDrawing';
import { slideAt } from './videoRules';

// How long one slide takes to fade into the next
export const CROSS_FADE_SECONDS = 0.35;
// The poster on a country's card: 2:3, in the middle of the paper
const POSTER_BOX = { x: 220, y: 420, width: 640, height: 960 };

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
  drawCardFrame(intro.ctx, layout);
  intro.ctx.textAlign = 'center';
  intro.ctx.textBaseline = 'alphabetic';
  drawKicker(intro.ctx, layout, 'My travels in photos');
  drawTitle(intro.ctx, layout, map.name);
  const mapHeight = drawCardMap(intro.ctx, {
    layout,
    top: layout.mapTop,
    shownMap: WORLD_VIEW,
    marked: new Set(countryCodes),
    splitUk: Boolean(map.splitUk),
    colours: cleanCountryColours(design?.countries ?? null),
  });
  intro.ctx.fillStyle = C.title;
  const introWords = `${photoCount} ${word(photoCount, 'photo', 'photos')} from ${plan.countries} ${word(plan.countries, 'country', 'countries')}`;
  // In the middle of the room between the map and the site's strip
  const introY = (layout.mapTop + mapHeight + layout.stripTop) / 2 + 25;
  fittedText(intro.ctx, introWords, { x: middle, y: introY, width: layout.width - 200, max: 80, min: 36, family: 'TravelFont' });
  drawSiteStrip(intro.ctx, layout);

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

  // Each country's card, made once
  const titles = new Map();
  const titleCard = (code) => {
    if (!titles.has(code)) {
      const card = cardCanvas(layout);
      drawCardFrame(card.ctx, layout);
      card.ctx.textAlign = 'center';
      card.ctx.textBaseline = 'alphabetic';
      drawKicker(card.ctx, layout, 'Next stop');
      const poster = posters.get(code);
      if (!poster || !drawPictureCover(card.ctx, poster, POSTER_BOX)) {
        card.ctx.fillStyle = C.visits[pastelNumberFor(code) - 1] ?? C.visits[0];
        card.ctx.fillRect(POSTER_BOX.x, POSTER_BOX.y, POSTER_BOX.width, POSTER_BOX.height);
      }
      card.ctx.strokeStyle = C.brown;
      card.ctx.lineWidth = 4;
      card.ctx.strokeRect(POSTER_BOX.x, POSTER_BOX.y, POSTER_BOX.width, POSTER_BOX.height);
      card.ctx.fillStyle = C.title;
      fittedText(card.ctx, countryName(code), { x: middle, y: POSTER_BOX.y + POSTER_BOX.height + 120, width: layout.width - 200, max: 96, min: 44, family: 'TravelFont' });
      drawSiteStrip(card.ctx, layout);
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
    if (place) fittedText(ctx, place, { x: middle, y: layout.height - layout.clearBottom - 110, width: layout.width - 200, max: 72, min: 36, family: 'TravelFont' });
    if (month) fittedText(ctx, month, { x: middle, y: layout.height - layout.clearBottom - 50, width: layout.width - 200, max: 38, min: 24, family: 'Poppins', weight: '500' });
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
