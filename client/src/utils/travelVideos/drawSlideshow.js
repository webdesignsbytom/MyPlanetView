// The photo slideshow as a video (job 8) on the share cards' ticket (24 Dec 2026, the user's wish:
// "ship them to the live side replacing the old ones"; utils/pictures/ticketPictures.js), Navy,
// Cream or Admit one (`look`, the person's choice): a ticket with the world and its photos'
// countries, then the photos in the order taken, each across the frame with a slow pan and zoom
// and its words on a small ticket at the foot, a "Next stop" ticket with the country's shape
// before each change of country (as the site's own slideshow puts a title card there), then
// "The end" with a few of its photos as prints. Slides cross-fade.
import { frameCanvas, slideshowEndFrame, slideshowIntroFrame, slideshowPhotoFrame, slideshowTitleFrame, ticketFramesReady } from '@/utils/pictures/ticketPictures';
import { easeOut, frameStore, panAndZoom } from './videoDrawing';
import { slideAt } from './videoRules';

// How long one slide takes to fade into the next
export const CROSS_FADE_SECONDS = 0.35;

/**
 * Get a slideshow ready to draw. -> `{ draw(ctx, t) }`
 * @param {{ map, plan, pictures, look }} scene `plan` from slideshowPlan; `pictures` each shown
 *   photo's loaded picture by its id; `look` the ticket
 */
export async function slideshowPainter({ map, plan, pictures, look = 'navy' }) {
  await ticketFramesReady();
  const photos = plan.photos;
  const stops = [...new Set(photos.map((photo) => photo.countryCode).filter(Boolean))];
  const photoIndex = new Map(photos.map((photo, i) => [photo.id, i]));
  const name = map.name;
  // The cards, each drawn once: the first, the last, and a country's while it's wanted
  const intro = frameCanvas((ctx) => slideshowIntroFrame(ctx, look, { name, splitUk: Boolean(map.splitUk), photos }));
  const end = frameCanvas((ctx) => slideshowEndFrame(ctx, look, { name, photos, pictures: photos.map((photo) => pictures.get(photo.id)).filter(Boolean) }));
  const titleCard = frameStore((code) => frameCanvas((ctx) => slideshowTitleFrame(ctx, look, { code, photos, stop: stops.indexOf(code) + 1, stops: stops.length })), 2);

  const drawSlide = (ctx, slide, local) => {
    if (slide.kind === 'intro') ctx.drawImage(intro, 0, 0);
    else if (slide.kind === 'end') ctx.drawImage(end, 0, 0);
    else if (slide.kind === 'title') ctx.drawImage(titleCard(slide.countryCode), 0, 0);
    else {
      const index = photoIndex.get(slide.photo.id) ?? 0;
      const move = panAndZoom(index, slide.seconds ? Math.min(1, local / slide.seconds) : 0);
      slideshowPhotoFrame(ctx, look, { photo: slide.photo, picture: pictures.get(slide.photo.id), index, count: photos.length, move });
    }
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
