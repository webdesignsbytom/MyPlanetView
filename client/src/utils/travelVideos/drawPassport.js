// The passport flicked through (job 8) on the share cards' ticket (24 Dec 2026, the user's wish:
// "ship them to the live side replacing the old ones"; utils/pictures/ticketPictures.js), Navy,
// Cream or Admit one (`look`, the person's choice): "My passport" over the world with its
// pages' countries, then a ticket a page in the order visited, its landmark stamps (the site's
// round rubber stamps, each with its landmark's icon) landing one after another, each page
// cross-fading into the next, and it ends on the totals. Never a photo: the stamps are ink, and
// the passport is read as a viewer sees it (hidden photos stamp nothing).
import { frameCanvas, passportCoverFrame, passportPageFrame, passportPageStamps, passportStampWords, placeStamps, stampIconsOf, ticketFramesReady } from '@/utils/pictures/ticketPictures';
import { easeOut, frameStore } from './videoDrawing';
import { progressOf } from './videoRules';

// How long a stamp takes to land
const LAND_SECONDS = 0.35;

/**
 * Get a passport ready to draw: fonts and the stamps' icons loaded. -> `{ draw(ctx, t) }`
 * @param {{ map, passport, plan, look }} scene `map` the map page's, `plan` from passportPlan, `look` the ticket
 */
export async function passportPainter({ map = null, passport, plan, look = 'navy' }) {
  const shown = plan.pages;
  const [icons] = await Promise.all([Promise.all(shown.map((entry) => stampIconsOf(entry.stamps.map((s) => s.stamp)))), ticketFramesReady()]);
  const name = map?.name ?? passport?.map?.name ?? '';
  const splitUk = Boolean(map?.splitUk ?? passport?.map?.splitUk);
  const pages = shown.map((entry) => entry.page);
  const cover = frameCanvas((ctx) => passportCoverFrame(ctx, look, { name, pages, splitUk }));
  const end = frameCanvas((ctx) => passportCoverFrame(ctx, look, { name, pages, splitUk, ending: 'Thanks for watching' }));
  // A page without its stamps, and where its stamps go (each drawn once), while it's wanted
  const page = frameStore((index) => {
    const entry = shown[index];
    let laid = [];
    const canvas = frameCanvas((ctx) => {
      const { area, c } = passportPageFrame(ctx, look, { page: entry.page, index, count: shown.length });
      laid = passportPageStamps(area, c, { stamps: passportStampWords({ ...entry.page, stamps: entry.stamps.map((s) => s.stamp) }), icons: icons[index], seed: 3 + index });
    });
    return { canvas, laid };
  }, 2);

  // Page `index` at `t`: its stamps landed so far
  const drawPage = (ctx, index, t) => {
    const { canvas, laid } = page(index);
    ctx.drawImage(canvas, 0, 0);
    placeStamps(ctx, laid, (i) => easeOut(progressOf(t, shown[index].stamps[i].at, LAND_SECONDS)));
  };
  // `under` drawn, then `over` fading in over it, `p` of the way
  const fade = (ctx, p, under, over) => {
    under();
    if (p <= 0) return;
    ctx.save();
    ctx.globalAlpha = easeOut(Math.min(1, p));
    over();
    ctx.restore();
  };

  function draw(ctx, t) {
    if (!shown.length) {
      ctx.drawImage(t >= plan.end.at ? end : cover, 0, 0);
      return;
    }
    if (t >= plan.end.at) {
      // The last page, then the totals fading in over it
      fade(ctx, progressOf(t, plan.end.at, 0.4), () => drawPage(ctx, shown.length - 1, t), () => ctx.drawImage(end, 0, 0));
      return;
    }
    if (t < shown[0].at) {
      // The cover, then the first page coming in as it opens
      fade(ctx, progressOf(t, plan.open.at, plan.open.seconds), () => ctx.drawImage(cover, 0, 0), () => drawPage(ctx, 0, t));
      return;
    }
    let index = 0;
    while (index + 1 < shown.length && shown[index + 1].at <= t) index += 1;
    const entry = shown[index];
    const turn = progressOf(t, entry.turnAt, entry.at + entry.seconds - entry.turnAt);
    if (turn > 0 && index + 1 < shown.length) fade(ctx, turn, () => drawPage(ctx, index, t), () => drawPage(ctx, index + 1, t));
    else drawPage(ctx, index, t);
  }
  return { draw };
}
