// The postcards' ticket styles (24 Dec 2026, the user's wish, of the picture lab's ticket postcards:
// "these post cards are great we need to make sure they are a option to select in the post card
// panel"): the card on the share cards' tickets, navy, cream or admit one (postcardRules.js
// POSTCARD_TICKET_STYLES). The front: its picture as a white-edged print on the ticket, and on the
// stub its words (frontWordsOf: "Greetings from", the place, the line under it), the place's
// outline, the day it was sent and a barcode. The back: the ticket torn down the middle, the
// message in the card's hand on the left; the stamp, a gold postmark, "To" and the photo's credit
// on the right. The ticket has its own lettering (Gelasio), so the maker's Lettering is for the
// other styles. drawPostcard.js loads this only for a ticket style.
import { TICKET_PARTS as P } from '@/utils/shareCard/ticketCards';
import { fittedText, font, textLines } from '@/utils/shareCard/drawShareCard';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { POSTCARD_HEIGHT, POSTCARD_WIDTH, arcText, drawCover, drawModel, drawOutline, frontWordsOf, messageFaceOf, messageLayout } from './drawPostcard';
import { POSTCARD_TICKET_STYLES } from './postcardRules';

const W = POSTCARD_WIDTH;
const H = POSTCARD_HEIGHT;
// The ticket on the card: its paper shows round it
const TICKET = Object.freeze({ x: 40, y: 40, w: W - 80, h: H - 80 });
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];

/** The ticket look (ticketCards.js TICKET_LOOKS' navy, cream, window) a style is drawn in. */
export const ticketLookOf = (style) => POSTCARD_TICKET_STYLES[style] ?? 'navy';

const sizeOf = (img) => ({ w: img?.naturalWidth || img?.width || 1, h: img?.naturalHeight || img?.height || 1 });
const dayOf = (value) => {
  const d = value ? new Date(value) : null;
  return d && !Number.isNaN(d.getTime()) ? { day: d.getUTCDate(), month: d.getUTCMonth(), year: d.getUTCFullYear() } : null;
};

// The front's picture as a white-edged print, turned a little, in `area`: a photo filling it, a
// poster (`whole`) at its own shape
function print(ctx, area, picture, whole) {
  const border = 16;
  let w = area.w - 70;
  let h = area.h - 44;
  if (whole) {
    const { w: iw, h: ih } = sizeOf(picture);
    const scale = Math.min((w - border * 2) / iw, (h - border * 2) / ih);
    w = iw * scale + border * 2;
    h = ih * scale + border * 2;
  }
  ctx.save();
  ctx.translate(area.x + area.w / 2, area.y + area.h / 2);
  ctx.rotate((-2 * Math.PI) / 180);
  ctx.save();
  ctx.shadowColor = P.INK.shade;
  ctx.shadowBlur = 26;
  ctx.shadowOffsetY = 10;
  ctx.fillStyle = P.INK.stampPaper;
  ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.restore();
  drawCover(ctx, picture, { x: -w / 2 + border, y: -h / 2 + border, w: w - border * 2, h: h - border * 2 });
  ctx.restore();
}

// The place's name on the stub: one line as big as fits, else two smaller. -> how much lower
// what's under it goes
function stubName(ctx, name, { x, y, width, colour }) {
  ctx.fillStyle = colour;
  ctx.textAlign = 'center';
  for (let size = 64; size >= 36; size -= 2) {
    ctx.font = font(size, 'Gelasio', '700');
    if (ctx.measureText(name).width <= width) {
      ctx.fillText(name, x, y);
      return 0;
    }
  }
  ctx.font = font(36, 'Gelasio', '700');
  const lines = textLines(ctx, name, width, 2);
  lines.forEach((line, i) => ctx.fillText(line, x, y - 20 + i * 40));
  return lines.length > 1 ? 22 : 0;
}

/** The front of a ticket-style card: the picture as a print, the words and the place on the stub. */
export function drawTicketFront(ctx, card, art, images) {
  const c = P.lookOf(ticketLookOf(card.style));
  const { L } = c;
  const { x, y, w, h } = TICKET;
  const stubW = 340;
  const px = x + w - stubW;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  P.backdrop(ctx, W, H, L);
  P.sideTicket(ctx, { x, y, w, h, px, pr: 24, L });
  const area = { x: x + 24, y: y + 30, w: px - x - 34, h: h - 60 };
  if (images?.cover) print(ctx, area, images.cover, Boolean(art.cover?.isPoster));
  else if (art.outline) drawOutline(ctx, art.outline, { x: area.x + 70, y: area.y + 70, w: area.w - 140, h: area.h - 140 }, { ...c.shape, edgeWidth: 3 });
  // The stub
  const words = frontWordsOf(card, art);
  const cx = px + stubW / 2;
  let sy = y + 82;
  if (c.window) {
    P.say(ctx, 'Admit one', { x: cx, y: y + 80, width: stubW - 70, max: 28, colour: L.sub, spacing: 8 });
    sy = y + 128;
  }
  P.say(ctx, words.ribbon, { x: cx, y: sy, width: stubW - 60, max: 24, colour: L.sub, spacing: 5 });
  const lower = stubName(ctx, words.name, { x: cx, y: sy + 74, width: stubW - 50, colour: L.ink });
  let shapeTop = sy + 110 + lower;
  if (words.subtitle) {
    P.say(ctx, words.subtitle, { x: cx, y: sy + 116 + lower, width: stubW - 50, max: 26, min: 14, colour: L.sub, weight: 'italic 400' });
    shapeTop += 36;
  }
  const day = dayOf(card.sentAt);
  const shapeBottom = y + h - (day ? 196 : 160);
  if (art.outline && shapeBottom - shapeTop > 60) drawOutline(ctx, art.outline, { x: px + 50, y: shapeTop, w: stubW - 100, h: shapeBottom - shapeTop }, { ...c.shape, edgeWidth: 2.5 });
  if (day) P.say(ctx, `${day.day} ${MONTHS[day.month]} ${day.year}`, { x: cx, y: y + h - 152, width: stubW - 60, max: 26, colour: L.ink, spacing: 4 });
  P.barcode(ctx, px + 50, y + h - 126, stubW - 100, 42, 7, c.strip);
  P.say(ctx, DISPLAY_BUSINESS_URL, { x: cx, y: y + h - 44, width: stubW - 60, max: 18, colour: L.muted, spacing: 2 });
}

// The stamp: white and perforated, with the landmark's model on a sky, else the place's poster or
// the card's picture, else the place's outline on navy; the place's name under it
function stamp(ctx, box, art, images) {
  const sheet = document.createElement('canvas');
  sheet.width = box.w;
  sheet.height = box.h;
  const s = sheet.getContext('2d');
  if (!s) return;
  s.fillStyle = P.INK.stampPaper;
  s.fillRect(0, 0, box.w, box.h);
  const pic = { x: 14, y: 14, w: box.w - 28, h: box.h - 56 };
  const picture = images?.poster ?? images?.cover;
  if (images?.stampModel && art.stampModel) {
    s.fillStyle = P.INK.sky;
    s.fillRect(pic.x, pic.y, pic.w, pic.h);
    drawModel(s, images.stampModel, art.stampModel.aspect, { cx: pic.x + pic.w / 2, bottom: pic.y + pic.h - 6, height: pic.h - 16, maxWidth: pic.w - 12 });
  } else if (picture) drawCover(s, picture, pic, { focusY: 0.35 });
  else {
    s.fillStyle = P.INK.navy;
    s.fillRect(pic.x, pic.y, pic.w, pic.h);
    if (art.outline) drawOutline(s, art.outline, { x: pic.x + 10, y: pic.y + 10, w: pic.w - 20, h: pic.h - 20 }, { fill: P.INK.stampPaper, edge: P.INK.navy, edgeWidth: 1.5 });
  }
  s.fillStyle = P.INK.navy;
  s.textAlign = 'center';
  s.textBaseline = 'alphabetic';
  fittedText(s, art.placeName.toUpperCase(), { x: box.w / 2, y: box.h - 18, width: box.w - 28, max: 17, min: 10, family: 'Gelasio', weight: '700' });
  // Its perforated edge: half-holes cut all round
  s.globalCompositeOperation = 'destination-out';
  const hole = 6;
  const holeAt = (hx, hy) => {
    s.beginPath();
    s.arc(hx, hy, hole, 0, Math.PI * 2);
    s.fill();
  };
  for (let hx = 8; hx <= box.w - 4; hx += 16) [0, box.h].forEach((hy) => holeAt(hx, hy));
  for (let hy = 8; hy <= box.h - 4; hy += 16) [0, box.w].forEach((hx) => holeAt(hx, hy));
  s.globalCompositeOperation = 'source-over';
  ctx.save();
  ctx.shadowColor = P.INK.shade;
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 4;
  ctx.drawImage(sheet, box.x, box.y);
  ctx.restore();
}

// The postmark in the ticket's gold: two rings, the place round the top, the day in the middle
// (none for a card not sent yet), waves across the stamp beside it
function postmark(ctx, { cx, cy, r, linesTo, place, sentAt, colour }) {
  const day = dayOf(sentAt);
  ctx.save();
  ctx.globalAlpha = 0.85;
  ctx.strokeStyle = colour;
  ctx.fillStyle = colour;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(cx, cy, r - 24, 0, Math.PI * 2);
  ctx.stroke();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  let size = 15;
  let words = place.toUpperCase();
  const room = (r - 12) * Math.PI * 0.9;
  ctx.font = font(size, 'Gelasio', '700');
  while (size > 10 && ctx.measureText(words).width > room) ctx.font = font(--size, 'Gelasio', '700');
  while (words.length > 2 && ctx.measureText(words).width > room) words = `${words.slice(0, -2).trimEnd()}…`;
  arcText(ctx, words, { cx, cy, r: r - 12 });
  if (day) {
    ctx.font = font(22, 'Gelasio', '700');
    ctx.fillText(`${day.day} ${MONTHS[day.month]}`, cx, cy - 8);
    ctx.font = font(18, 'Gelasio', '700');
    ctx.fillText(String(day.year), cx, cy + 16);
  }
  ctx.lineWidth = 3;
  for (let i = 0; i < 4; i++) {
    const y0 = cy - 27 + i * 18;
    ctx.beginPath();
    for (let lx = cx + r - 4; lx <= linesTo; lx += 4) {
      const ly = y0 + Math.sin((lx - cx) / 14) * 5;
      if (lx === cx + r - 4) ctx.moveTo(lx, ly);
      else ctx.lineTo(lx, ly);
    }
    ctx.stroke();
  }
  ctx.restore();
  ctx.textBaseline = 'alphabetic';
}

/** The back of a ticket-style card: the message and who it's from, the stamp, postmark, "To" and the credit. */
export function drawTicketBack(ctx, card, art, images) {
  const c = P.lookOf(ticketLookOf(card.style));
  const { L } = c;
  const { x, y, w, h } = TICKET;
  const px = W / 2 + 40;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  P.backdrop(ctx, W, H, L);
  P.sideTicket(ctx, { x, y, w, h, px, pr: 24, L });
  // The message, then who it's from, in the card's hand
  const lx = x + 56;
  const lw = px - x - 56 - 50;
  P.say(ctx, c.window ? 'Admit one · post card' : 'Post card', { x: (x + px) / 2, y: y + 78, width: lw, max: 24, colour: L.sub, spacing: 9 });
  const hand = messageFaceOf(card);
  const { size, lineHeight, lines } = messageLayout(ctx, card.message, { w: lw, h: 430, max: hand.max, min: hand.min, family: hand.family, weight: hand.weight });
  ctx.fillStyle = L.ink;
  ctx.textAlign = 'left';
  ctx.font = font(size, hand.family, hand.weight);
  lines.forEach((line, i) => ctx.fillText(line, lx, y + 120 + size + i * lineHeight));
  if (card.fromName) {
    ctx.textAlign = 'right';
    fittedText(ctx, card.fromName, { x: px - 50, y: y + h - 64, width: lw - 60, max: 44, min: 26, family: hand.family, weight: hand.weight });
  }
  ctx.textAlign = 'center';
  // The stamp and postmark
  const rx = px + 50;
  const rr = x + w - 50;
  const box = { x: rr - 160, y: y + 44, w: 160, h: 196 };
  stamp(ctx, box, art, images);
  postmark(ctx, { cx: box.x - 60, cy: box.y + 142, r: 72, linesTo: box.x + box.w - 10, place: art.placeName, sentAt: card.sentAt, colour: L.sub });
  // "To" and the address lines (a name only)
  const first = y + 420;
  P.say(ctx, 'To', { x: rx, y: first - 14, width: 80, max: 24, colour: L.sub, spacing: 4, align: 'left' });
  if (card.toName) {
    ctx.fillStyle = L.ink;
    ctx.textAlign = 'left';
    fittedText(ctx, card.toName, { x: rx + 66, y: first - 14, width: rr - rx - 66, max: 44, min: 24, family: hand.family, weight: hand.weight });
    ctx.textAlign = 'center';
  }
  ctx.fillStyle = L.rule;
  for (let i = 0; i < 3; i++) ctx.fillRect(rx, first + i * 70, rr - rx, 2);
  // The barcode, then the landmark photo's credit and the site
  P.barcode(ctx, rx, y + h - 118, 180, 30, 11, c.strip);
  if (art.credit) P.say(ctx, `${art.credit}  ·  ${DISPLAY_BUSINESS_URL}`, { x: rr, y: y + h - 40, width: rr - rx, max: 15, min: 10, colour: L.muted, align: 'right' });
  else P.say(ctx, DISPLAY_BUSINESS_URL, { x: rr, y: y + h - 40, width: rr - rx, max: 18, colour: L.muted, spacing: 2, align: 'right' });
}
