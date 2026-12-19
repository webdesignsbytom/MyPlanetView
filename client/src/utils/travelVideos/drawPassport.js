// The passport flicked through (job 8): the book on the site's navy, its cover in the map's
// leather and foil (the plan's, or the colour and lettering chosen), the cover swinging open,
// then a visa page a place in the order visited, its entry stamp landing, then up to four
// landmark stamps one after another, each in its own shape, tilt and ink as the passport has
// them; each page turns to the next. The site's address is on the desk under the book, and it
// ends on the totals and the address. Never a photo:
// the stamps are ink, and the passport is read as a viewer sees it (hidden photos stamp nothing).
import { SHARE_CARD_ATLAS as A, TRAVEL_VIDEO_COLOURS as V } from '@/utils/constants/brandColours';
import { CompanyName, DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { countryName } from '@/utils/map/countries';
import { planCoverColour, planLettering, stampDate, stampLook } from '@/utils/passport/passportBook';
import { STAMP_GEOMETRY } from '@/utils/passport/stampShapes';
import { stampOwnName } from '@/utils/passport/stampOwnName';
import { OWN_NAME_DOT } from '@/utils/passport/stampScripts';
import { cardCanvas, fittedText, font, loadFonts } from '@/utils/shareCard/drawShareCard';
import { VIDEO_LAYOUT, drawEndCard, easeOut, easeOutBack, word } from './videoDrawing';
import { progressOf } from './videoRules';

// The book on the frame: one page at a time, the spine on its left
export const BOOK = Object.freeze({ x: 150, y: 440, width: 780, height: 1100, radius: 26 });
// How long a stamp takes to come down
const STAMP_SECONDS = 0.2;
// Where a page's four landmark stamps land, their boxes' middles
const STAMP_SPOTS = [
  [BOOK.x + 215, BOOK.y + 720],
  [BOOK.x + 565, BOOK.y + 700],
  [BOOK.x + 225, BOOK.y + 945],
  [BOOK.x + 555, BOOK.y + 960],
];
const STAMP_BOX = 290;
// What heads a page's entry stamp, as the passport's (EntryStamp)
const HEADING = { LIVED: 'RESIDENT', VISITED: 'ADMITTED' };

async function loadBookFonts() {
  await loadFonts();
  if (typeof document === 'undefined' || !document.fonts?.load) return;
  try {
    await Promise.all([document.fonts.load('600 30px Gelasio'), document.fonts.load('700 30px Gelasio')]);
  } catch {
    // The book is still drawn, in the browser's own serif
  }
}

const serif = (size, weight = '600') => font(size, 'Gelasio', weight);

/** A cover's leather and foil: the map's chosen colour and lettering, else its plan's. */
export function coverLook(map) {
  const colour = V.covers[map?.passportColour] ?? V.covers[planCoverColour(map?.plan)];
  const foil = V.foils[map?.passportLettering] ?? V.foils[planLettering(map?.plan)];
  return { colour, foil };
}

/** An ink class of the passport's (stampLook) as the colour the video prints it in. */
export const inkOf = (inkClass) => V.inks[inkClass] ?? V.inks['text-colour6'];

function roundedRect(ctx, x, y, width, height, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + width - r, y);
  ctx.arc(x + width - r, y + r, r, -Math.PI / 2, 0);
  ctx.lineTo(x + width, y + height - r);
  ctx.arc(x + width - r, y + height - r, r, 0, Math.PI / 2);
  ctx.lineTo(x + r, y + height);
  ctx.arc(x + r, y + height - r, r, Math.PI / 2, Math.PI);
  ctx.lineTo(x, y + r);
  ctx.arc(x + r, y + r, r, Math.PI, Math.PI * 1.5);
  ctx.closePath();
}

/** The cover: leather, a foil frame, the site's name, a compass crest, PASSPORT and the map's name. */
function drawCover(ctx, map) {
  const { colour, foil } = coverLook(map);
  const middle = BOOK.x + BOOK.width / 2;
  roundedRect(ctx, BOOK.x, BOOK.y, BOOK.width, BOOK.height, BOOK.radius);
  ctx.fillStyle = colour;
  ctx.fill();
  ctx.strokeStyle = foil;
  ctx.lineWidth = 3;
  roundedRect(ctx, BOOK.x + 34, BOOK.y + 34, BOOK.width - 68, BOOK.height - 68, 12);
  ctx.stroke();
  ctx.fillStyle = foil;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  if ('letterSpacing' in ctx) ctx.letterSpacing = '8px';
  fittedText(ctx, CompanyName.toUpperCase(), { x: middle, y: BOOK.y + 190, width: BOOK.width - 160, max: 40, min: 22, family: 'Gelasio', weight: '600' });
  fittedText(ctx, 'PASSPORT', { x: middle, y: BOOK.y + 820, width: BOOK.width - 160, max: 76, min: 40, family: 'Gelasio', weight: '700' });
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
  fittedText(ctx, map?.name ?? '', { x: middle, y: BOOK.y + 900, width: BOOK.width - 160, max: 40, min: 22, family: 'Gelasio', weight: '600' });
  // The crest: a globe's rings and a compass star
  const cy = BOOK.y + 470;
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.arc(middle, cy, 150, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(middle, cy, 125, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  for (let i = 0; i < 8; i++) {
    const angle = -Math.PI / 2 + (i * Math.PI) / 4;
    const r = i % 2 ? 40 : 110;
    const x = middle + Math.cos(angle) * r;
    const y = cy + Math.sin(angle) * r;
    if (i) ctx.lineTo(x, y);
    else ctx.moveTo(x, y);
  }
  ctx.closePath();
  ctx.fill();
}

/** A page: cream paper, faint ruled lines, the shadow of the spine, and its number. */
function drawPaper(ctx, number) {
  roundedRect(ctx, BOOK.x, BOOK.y, BOOK.width, BOOK.height, BOOK.radius);
  ctx.fillStyle = V.page;
  ctx.fill();
  ctx.strokeStyle = V.pageEdge;
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.strokeStyle = V.pageRule;
  ctx.lineWidth = 1.5;
  for (let y = BOOK.y + 120; y < BOOK.y + BOOK.height - 60; y += 46) {
    ctx.beginPath();
    ctx.moveTo(BOOK.x + 60, y);
    ctx.lineTo(BOOK.x + BOOK.width - 50, y);
    ctx.stroke();
  }
  const spine = ctx.createLinearGradient(BOOK.x, 0, BOOK.x + 70, 0);
  spine.addColorStop(0, V.spine);
  spine.addColorStop(1, V.clear);
  ctx.fillStyle = spine;
  ctx.fillRect(BOOK.x, BOOK.y, 70, BOOK.height);
  ctx.fillStyle = V.pageInk;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  ctx.font = serif(26);
  ctx.fillText(String(number), BOOK.x + BOOK.width / 2, BOOK.y + BOOK.height - 40);
}

// Stamping: `p` (0 to 1) of the way down, coming from above bigger and faint
function stamping(ctx, p, x, y, tilt, drawIt) {
  if (p <= 0) return;
  const scale = 1 + 0.7 * (1 - easeOutBack(p));
  ctx.save();
  ctx.globalAlpha = Math.min(0.92, p * 2);
  ctx.translate(x, y);
  ctx.rotate((tilt * Math.PI) / 180);
  ctx.scale(scale, scale);
  drawIt();
  ctx.restore();
}

/**
 * A visa page's entry stamp, as the passport's (EntryStamp): a ruled box, its heading, the place
 * with its own name under it (日本; 16 Dec 2026) where that isn't the English one, and the day.
 */
function drawEntryStamp(ctx, page, p) {
  const { tilt, ink } = stampLook(`entry-${page.countryCode}`);
  const colour = inkOf(ink);
  const own = stampOwnName(page.countryCode);
  stamping(ctx, p, BOOK.x + BOOK.width / 2, BOOK.y + 380, tilt, () => {
    ctx.strokeStyle = colour;
    ctx.fillStyle = colour;
    ctx.lineWidth = 7;
    roundedRect(ctx, -260, -140, 520, 280, 16);
    ctx.stroke();
    ctx.lineWidth = 2;
    roundedRect(ctx, -244, -124, 488, 248, 8);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(-220, -70);
    ctx.lineTo(220, -70);
    ctx.moveTo(-220, 52);
    ctx.lineTo(220, 52);
    ctx.stroke();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    fittedText(ctx, `${CompanyName.toUpperCase()} · ${HEADING[page.status] || 'ENTRY'}`, { x: 0, y: -86, width: 440, max: 20, min: 12, family: 'Gelasio', weight: '600' });
    const name = countryName(page.countryCode).toUpperCase();
    if (own) {
      fittedText(ctx, name, { x: 0, y: -6, width: 440, max: 44, min: 22, family: 'Gelasio', weight: '700' });
      inLanguage(ctx, own.lang, () => fittedText(ctx, own.name, { x: 0, y: 36, width: 440, max: 32, min: 16, family: 'Gelasio', weight: '600' }));
    } else {
      fittedText(ctx, name, { x: 0, y: 14, width: 440, max: 54, min: 22, family: 'Gelasio', weight: '700' });
    }
    fittedText(ctx, stampDate(page.enteredOn) || 'DATE NOT KNOWN', { x: 0, y: 104, width: 440, max: 30, min: 16, family: 'Gelasio', weight: '600' });
  });
}

// Words in a place's own language and script, tagged so the browser draws them in the right
// type (日本 in Japanese, not Chinese), where it can tag a canvas's words
function inLanguage(ctx, lang, drawIt) {
  const tagged = Boolean(lang) && 'lang' in ctx;
  const before = tagged ? ctx.lang : null;
  if (tagged) ctx.lang = lang;
  drawIt();
  if (tagged) ctx.lang = before;
}

// A stamp shape's outline (stampShapes.js), in its own units
function shapePath(ctx, shape) {
  ctx.beginPath();
  if (shape.tag === 'circle') ctx.arc(shape.cx, shape.cy, shape.r, 0, Math.PI * 2);
  else if (shape.tag === 'ellipse') ctx.ellipse(shape.cx, shape.cy, shape.rx, shape.ry, 0, 0, Math.PI * 2);
  else if (shape.tag === 'rect') roundedRect(ctx, shape.x, shape.y, shape.width, shape.height, shape.rx);
  else {
    shape.points.split(' ').forEach((pair, i) => {
      const [x, y] = pair.split(',').map(Number);
      if (i) ctx.lineTo(x, y);
      else ctx.moveTo(x, y);
    });
    ctx.closePath();
  }
}

// Where a stamp's words go: the name's line, a share of the way down, and its room, a share of
// the width. A triangle's in its wide top, a diamond's narrower, as its sides close in
const WORDS_PLACE = { usual: [0.5, 0.74], triangle: [0.33, 0.62], diamond: [0.5, 0.56] };

/**
 * A landmark's stamp: its shape's two borders, the name across it and the day under it ("BEEN
 * HERE" for a tick), with its country's own name after the day (`own`, as the passport's).
 */
function drawLandmarkStamp(ctx, stamp, [x, y], p, own) {
  const look = stampLook(stamp.landmarkId);
  const geometry = STAMP_GEOMETRY[look.shape];
  const colour = inkOf(look.ink);
  const scale = STAMP_BOX / Math.max(geometry.width, geometry.height);
  stamping(ctx, p, x, y, look.tilt, () => {
    ctx.scale(scale, scale);
    ctx.translate(-geometry.width / 2, -geometry.height / 2);
    ctx.strokeStyle = colour;
    ctx.fillStyle = colour;
    ctx.lineWidth = 6;
    shapePath(ctx, geometry.outer);
    ctx.stroke();
    ctx.lineWidth = 2;
    shapePath(ctx, geometry.inner);
    ctx.stroke();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'alphabetic';
    const middleX = geometry.width / 2;
    const [down, across] = WORDS_PLACE[look.shape] || WORDS_PLACE.usual;
    const middleY = geometry.height * down;
    const room = geometry.width * across;
    fittedText(ctx, String(stamp.name).toUpperCase(), { x: middleX, y: middleY, width: room, max: 22, min: 9, family: 'Gelasio', weight: '700', step: 1 });
    const day = stamp.ticked && !stamp.photo ? 'BEEN HERE' : stampDate(stamp.stampedOn);
    const line = [day, own?.name].filter(Boolean).join(OWN_NAME_DOT);
    if (line) inLanguage(ctx, own?.lang, () => fittedText(ctx, line, { x: middleX, y: middleY + 30, width: room * 0.9, max: 16, min: 9, family: 'Gelasio', weight: '600', step: 1 }));
  });
}

/** A visa page at `t`: its heading, the entry stamp, the landmark stamps landed so far, and how many more. */
function drawVisaPage(ctx, shown, t, number) {
  drawPaper(ctx, number);
  ctx.fillStyle = V.pageInk;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  if ('letterSpacing' in ctx) ctx.letterSpacing = '6px';
  fittedText(ctx, 'VISAS', { x: BOOK.x + BOOK.width / 2, y: BOOK.y + 90, width: 400, max: 30, min: 18, family: 'Gelasio', weight: '600' });
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
  drawEntryStamp(ctx, shown.page, progressOf(t, shown.entryAt, STAMP_SECONDS));
  const own = stampOwnName(shown.page.countryCode);
  shown.stamps.forEach((item, i) => drawLandmarkStamp(ctx, item.stamp, STAMP_SPOTS[i], progressOf(t, item.at, STAMP_SECONDS), own));
  if (shown.more && shown.stamps.length && t >= shown.stamps[shown.stamps.length - 1].at) {
    ctx.fillStyle = V.pageInk;
    ctx.font = serif(28);
    ctx.fillText(`and ${shown.more} more ${word(shown.more, 'stamp', 'stamps')}`, BOOK.x + BOOK.width / 2, BOOK.y + BOOK.height - 100);
  }
}

// A page or the cover turning away to the left round the spine, `p` of the way, shaded as it goes
function turning(ctx, p, drawIt) {
  const width = Math.cos((p * Math.PI) / 2);
  if (width <= 0.01) return;
  ctx.save();
  ctx.translate(BOOK.x, 0);
  ctx.scale(width, 1);
  ctx.translate(-BOOK.x, 0);
  drawIt();
  ctx.globalAlpha = p * 0.8;
  ctx.fillStyle = V.turnShade;
  roundedRect(ctx, BOOK.x, BOOK.y, BOOK.width, BOOK.height, BOOK.radius);
  ctx.fill();
  ctx.restore();
}

/**
 * Get the passport ready to draw. -> `{ draw(ctx, t) }`
 * @param {{ passport, plan }} scene the passport as a viewer sees it, and passportPlan's plan
 */
export async function passportPainter({ passport, plan, layout = VIDEO_LAYOUT }) {
  await loadBookFonts();
  const map = passport.map;
  const totals = passport.totals || {};
  const middle = layout.width / 2;

  // The desk, the site's navy, with "My passport" in gold capitals and the map's name in cream
  // Gelasio over the book (the share card's new look, 19 Dec 2026), made once
  const desk = cardCanvas(layout);
  const d = desk.ctx;
  d.fillStyle = V.desk;
  d.fillRect(0, 0, layout.width, layout.height);
  d.textAlign = 'center';
  d.textBaseline = 'alphabetic';
  d.fillStyle = A.gold;
  if ('letterSpacing' in d) d.letterSpacing = '6px';
  fittedText(d, 'MY PASSPORT', { x: middle, y: layout.clearTop + 62, width: layout.width - 200, max: 28, min: 18, family: 'Gelasio', weight: '700' });
  if ('letterSpacing' in d) d.letterSpacing = '0px';
  d.fillStyle = V.deskInk;
  fittedText(d, map?.name ?? '', { x: middle, y: layout.clearTop + 140, width: layout.width - 180, max: 64, min: 34, family: 'Gelasio', weight: '700' });
  // The site's mark, under the book (over it, the corner's, it crowded the title), in the gold
  d.fillStyle = A.gold;
  d.font = font(32, 'Gelasio', '700');
  if ('letterSpacing' in d) d.letterSpacing = '3px';
  d.fillText(DISPLAY_BUSINESS_URL, middle, BOOK.y + BOOK.height + 70);
  if ('letterSpacing' in d) d.letterSpacing = '0px';

  // The end card
  const end = cardCanvas(layout);
  const countries = totals.countries ?? 0;
  const landmarks = totals.landmarks ?? 0;
  drawEndCard(end.ctx, {
    kicker: 'My passport',
    title: map?.name ?? '',
    numbers: [
      { value: countries, label: word(countries, 'country', 'countries') },
      { value: landmarks, label: `${word(landmarks, 'landmark', 'landmarks')} stamped` },
    ],
    line: totals.unesco ? `${totals.unesco} World Heritage ${word(totals.unesco, 'Site', 'Sites')}` : '',
    layout,
  });

  const pageAt = (t) => {
    let index = -1;
    for (let i = 0; i < plan.pages.length; i++) if (plan.pages[i].at <= t) index = i;
    return index;
  };

  function draw(ctx, t) {
    if (t >= plan.end.at) {
      ctx.drawImage(end.canvas, 0, 0);
      return;
    }
    ctx.drawImage(desk.canvas, 0, 0);
    const opening = progressOf(t, plan.open.at, plan.open.seconds);
    if (opening < 1 || !plan.pages.length) {
      // The closed cover, then swinging open over the first page (shut with none)
      if (opening > 0 && plan.pages.length) {
        drawVisaPage(ctx, plan.pages[0], plan.pages[0].at, 1);
        turning(ctx, easeOut(opening), () => drawCover(ctx, map));
      } else {
        drawCover(ctx, map);
      }
      return;
    }
    const index = Math.max(0, pageAt(t));
    const shown = plan.pages[index];
    const turn = progressOf(t, shown.turnAt, shown.at + shown.seconds - shown.turnAt);
    if (turn > 0 && index + 1 < plan.pages.length) {
      // The next page under the one turning away
      drawVisaPage(ctx, plan.pages[index + 1], plan.pages[index + 1].at, index + 2);
      turning(ctx, easeOut(turn), () => drawVisaPage(ctx, shown, t, index + 1));
    } else {
      drawVisaPage(ctx, shown, t, index + 1);
    }
  }

  return { draw };
}
