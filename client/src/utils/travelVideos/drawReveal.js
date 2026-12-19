// The map reveal (job 8; "build this first: it's the strongest of the three"): the share card's
// look as a story (its new one since 19 Dec 2026: cream paper, navy Gelasio, the watercolour
// map), the map filling in country by country in the order visited. Each place fades
// into its pastel (or the map design's colour) as a gold star is pressed on its pin, the count
// under the map climbs, the place and the year it was first visited show under it, the map's own
// strings between places been to draw from one to the next, and it ends on the total with the
// site's address. The map is redrawn only when a place has finished fading in: every other frame
// is that picture with the moving parts over it.
import { SHARE_CARD_ATLAS as A, TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { countryName } from '@/utils/map/countries';
import { pinOf } from '@/utils/map/mapStrings';
import { cleanCountryColours } from '@/utils/map/mapDesign';
import { cardMapView, cropAround } from '@/utils/shareCard/cardMapView';
import {
  MAP_BOTTOM_NO_ANTARCTICA,
  MAP_BOTTOM_WITH_ANTARCTICA,
  MAP_TOP,
  MAP_WIDTH,
  CARD_MAP_LOOK,
  cardCanvas,
  drawCardHeading,
  drawCardPaper,
  drawCardSite,
  drawMap,
  fillPlaces,
  fittedText,
  loadFonts,
  mapTransform,
  roundedRectPath,
} from '@/utils/shareCard/drawShareCard';
import { STAR_PRESS_SECONDS, VIDEO_LAYOUT, drawInvite, drawPressedStar, drawStringPart, easeOut, word } from './videoDrawing';
import { progressOf } from './videoRules';

// How long a place takes to fade in, a string to draw, the count to settle after it climbs, and
// the place's name to come in
const FADE_SECONDS = 0.3;
const STRING_SECONDS = 0.5;
const POP_SECONDS = 0.25;
const NAME_SECONDS = 0.2;
// A close-up's tallest on a video frame: room under it for the count and the place's name
export const REVEAL_CLOSE_UP_MAX = 680;
const STAR_RADIUS = 16;
// The count, its word and the place's name, as one block under the map (the word clear of a
// figure dipping below the line: Gelasio's are old style)
const BLOCK_HEIGHT = 330;

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
const COLOUR = /^#[0-9a-f]{6}(?:[0-9a-f]{2})?$/i;

/**
 * The map a reveal shows (`{ kind: 'world' }` or `{ kind: 'crop', view }`): the places close up
 * when they're near each other, one country among its neighbours (never a country's own map,
 * which has no neighbours to show), else the world.
 */
export function revealView(codes) {
  const view = cardMapView(codes);
  return view.kind === 'country' ? cropAround(codes) : view;
}

/** The map's box on the frame for a view (under the title's rule), its height following the view's shape within limits. */
export function revealBox(view, withAntarctica, layout = VIDEO_LAYOUT) {
  const box = { x: 70, y: layout.contentTop, width: layout.width - 140, height: 0 };
  box.height =
    view.kind === 'crop'
      ? clamp((box.width * view.view[3]) / view.view[2], layout.closeUpMin, REVEAL_CLOSE_UP_MAX)
      : ((withAntarctica ? MAP_BOTTOM_WITH_ANTARCTICA : MAP_BOTTOM_NO_ANTARCTICA) - MAP_TOP) * (box.width / MAP_WIDTH);
  return box;
}

/** The words under the count for a place reached: "France · 2014", "Japan" with no year. */
export const placeLine = (event) => (event ? `${countryName(event.code)}${event.year ? ` · ${event.year}` : ''}` : '');

/**
 * Get a reveal ready to draw: fonts loaded, the frame's still parts drawn once. -> `{ draw(ctx, t) }`
 * @param {{ map, design, timeline, strings, continents }} scene `timeline` from revealTimeline,
 *   `strings` from revealStrings, `continents` the map's count for the total
 */
export async function revealPainter({ map, design = null, timeline, strings = [], continents = null, layout = VIDEO_LAYOUT }) {
  await loadFonts();
  const events = timeline.events;
  const codes = events.map((event) => event.code);
  const colours = cleanCountryColours(design?.countries ?? null);
  const withAntarctica = codes.includes('AQ') || codes.includes('XS');
  const shown = revealView(codes);
  const view = shown.kind === 'crop' ? shown.view : null;
  const box = revealBox(shown, withAntarctica, layout);
  const at = mapTransform({ box, view });
  const pins = new Map(
    codes.map((code) => {
      const pin = pinOf(code);
      return [code, pin ? { x: at.x + pin.x * at.scale, y: at.y + pin.y * at.scale } : null];
    }),
  );
  const stringColour = COLOUR.test(design?.string ?? '') ? design.string : V.string;
  const middle = layout.width / 2;
  // The count's block, in the middle of the room between the map and the line over the address
  // (bigger when the map leaves the room: the world's map is short)
  const roomTop = box.y + box.height + 30;
  const roomBottom = layout.siteLineY - 120;
  const k = clamp((roomBottom - roomTop) / (BLOCK_HEIGHT * 1.25), 1, 1.4);
  const blockTop = roomTop + Math.max(0, (roomBottom - roomTop - BLOCK_HEIGHT * k) / 2);

  // The still parts: the paper, the kicker and title, the site's address
  const still = cardCanvas(layout);
  drawCardPaper(still.ctx, layout);
  still.ctx.textAlign = 'center';
  still.ctx.textBaseline = 'alphabetic';
  drawCardHeading(still.ctx, layout, 'My travels', map.name);
  drawCardSite(still.ctx, layout);

  // The map with the first `count` places coloured in, redrawn only when that changes
  const layer = cardCanvas(layout);
  let layerCount = -1;
  const mapWith = (count) => {
    if (count !== layerCount) {
      layer.ctx.drawImage(still.canvas, 0, 0);
      drawMap(layer.ctx, { box, highlight: new Set(codes.slice(0, count)), splitUk: Boolean(map.splitUk), colours, withAntarctica, view, ...CARD_MAP_LOOK });
      layerCount = count;
    }
    return layer.canvas;
  };

  function draw(ctx, t) {
    // The places done fading in are in the picture; those still fading go over it
    let settled = 0;
    while (settled < events.length && events[settled].at + FADE_SECONDS <= t) settled += 1;
    ctx.drawImage(mapWith(settled), 0, 0);
    ctx.save();
    roundedRectPath(ctx, box.x, box.y, box.width, box.height, CARD_MAP_LOOK.radius);
    ctx.clip();
    for (let i = settled; i < events.length && events[i].at <= t; i++) {
      fillPlaces(ctx, { box, codes: [events[i].code], colours, view, palette: CARD_MAP_LOOK.palette, alpha: easeOut(progressOf(t, events[i].at, FADE_SECONDS)) });
    }
    for (const string of strings) {
      const a = pins.get(string.from);
      const b = pins.get(string.to);
      if (string.at <= t && a && b) drawStringPart(ctx, { a, b, p: easeOut(progressOf(t, string.at, STRING_SECONDS)), colour: stringColour });
    }
    let reached = null;
    for (const event of events) {
      if (event.at > t) break;
      reached = event;
      const pin = pins.get(event.code);
      if (pin) drawPressedStar(ctx, { x: pin.x, y: pin.y, r: STAR_RADIUS, p: progressOf(t, event.at, STAR_PRESS_SECONDS), after: t - event.at - STAR_PRESS_SECONDS });
    }
    ctx.restore();

    // The count, bouncing a little as it climbs, and its word
    const count = reached?.count ?? 0;
    const pop = reached ? 1 + 0.25 * (1 - easeOut(progressOf(t, reached.at, POP_SECONDS))) : 1;
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    ctx.translate(middle, blockTop + 150 * k);
    ctx.scale(pop, pop);
    ctx.fillStyle = A.navy;
    fittedText(ctx, count.toLocaleString('en-GB'), { x: 0, y: 0, width: 700, max: Math.round(170 * k), min: 80, family: 'Gelasio', weight: '700' });
    ctx.restore();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = A.muted;
    if ('letterSpacing' in ctx) ctx.letterSpacing = '5px';
    fittedText(ctx, word(count, 'country', 'countries').toUpperCase(), { x: middle, y: blockTop + 235 * k, width: layout.width - 200, max: Math.round(36 * k), min: 22, family: 'Gelasio', weight: '700' });
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';

    // The place just reached, then at the end the continents and where to make your own
    const ending = progressOf(t, timeline.outroAt, 0.4);
    ctx.save();
    if (reached && ending < 1) {
      ctx.globalAlpha = (1 - ending) * easeOut(progressOf(t, reached.at, NAME_SECONDS));
      ctx.fillStyle = A.goldInk;
      fittedText(ctx, placeLine(reached), { x: middle, y: blockTop + 315 * k, width: layout.width - 200, max: Math.round(52 * k), min: 30, family: 'Gelasio', weight: 'italic 400' });
    }
    if (ending > 0) {
      ctx.globalAlpha = ending;
      if (continents) {
        ctx.fillStyle = A.goldInk;
        fittedText(ctx, `${continents} ${word(continents, 'continent', 'continents')}`, { x: middle, y: blockTop + 315 * k, width: layout.width - 200, max: Math.round(52 * k), min: 30, family: 'Gelasio', weight: 'italic 400' });
      }
      drawInvite(ctx, layout);
    }
    ctx.restore();
  }

  return { draw, box, view };
}
