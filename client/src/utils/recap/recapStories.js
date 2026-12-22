// "Your year in travel" as stories (10 Dec 2026, job 7): one story-shaped picture (1080 × 1920)
// for each of the recap's slides (recapSlides), to post one after another: the cover, the
// places on the map, the photos' numbers, the landmarks stamped, the trips and moments, and the
// year's card. In the share card's look and drawing (utils/shareCard/drawShareCard.js; since
// 19 Dec 2026 its new one, the user's wish: "update them all": cream paper in a fine gold edge,
// navy Gelasio, the watercolour map, the site's address in gold at the foot), its words clear of
// a story's top and bottom bands (cardLayout), what each shows in the middle of the room between
// the title's rule and the address. As every share picture, never a photo: the counts, the places
// and the names.
import { SHARE_CARD_ATLAS as A, SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { countryName } from '@/utils/map/countries';
import { cleanCountryColours } from '@/utils/map/mapDesign';
import { joinNames } from '@/utils/map/travellerNames';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import {
  CARD_MAP_LOOK,
  CARD_STATS_HEIGHT,
  canvasPng,
  cardCanvas,
  cardLayout,
  cardMap,
  cardMapBox,
  drawCardHeading,
  drawCardMap,
  drawCardPaper,
  drawCardSite,
  drawCardStats,
  drawShareCard,
  fittedText,
  font,
  loadFonts,
  nameLines,
  namesOf,
  roundedRectPath,
  textLines,
} from '@/utils/shareCard/drawShareCard';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { recapCardOptions, recapSlides } from './recap';

const count = (n) => Number(n || 0).toLocaleString('en-GB');
const word = (n, one, many) => (n === 1 ? one : many);

// The left and right edges of a story's lists and bars
const LEFT = 120;
const RIGHT = 960;
// A list's row: its name, a line under it, and the fine gold rule between rows
const ROW_HEIGHT = 120;
// A bar's row (the photos' countries): the name and count, the bar under them
const BAR_ROW_HEIGHT = 150;
// The gap between a story's map and what's under it
const GAP = 50;

/** What each story shows, for its picture's description. */
export const STORY_NAMES = Object.freeze({
  cover: 'the cover',
  places: 'the places',
  photos: 'the photos',
  stamps: 'the landmarks stamped',
  trips: 'the trips and moments',
  share: 'the year’s card',
});

/** A story's file name, from the year's card's: "my-planet-view-2025-story-1.png". */
export const storyFileName = (cardFileName, index) => `${String(cardFileName || 'my-planet-view.png').replace(/\.png$/i, '')}-story-${index + 1}.png`;

/** `text` from `x` (left-aligned), cut to `width`, in Gelasio (`weight` its weight or style). */
function leftText(ctx, text, { x = LEFT, y, width = RIGHT - LEFT, max, min = 20, weight = '700' }) {
  ctx.textAlign = 'left';
  fittedText(ctx, text, { x, y, width, max, min, family: 'Gelasio', weight });
  ctx.textAlign = 'center';
}

/** A line of words under the title's rule, in italics, in the gold. -> where the room under it starts */
function subLine(ctx, layout, text) {
  if (!text) return layout.contentTop;
  ctx.fillStyle = A.goldInk;
  fittedText(ctx, text, { x: layout.width / 2, y: layout.ruleY + 66, width: layout.width - 200, max: 34, min: 22, family: 'Gelasio', weight: 'italic 400' });
  return layout.ruleY + 120;
}

/** Spaced capitals over a list, in the gold. */
function listHeading(ctx, text, y) {
  ctx.fillStyle = A.goldInk;
  if ('letterSpacing' in ctx) ctx.letterSpacing = '5px';
  leftText(ctx, String(text).toUpperCase(), { y, max: 28, min: 18 });
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
}

/** The fine gold rule between two rows. */
function rowRule(ctx, y) {
  ctx.save();
  ctx.globalAlpha = 0.55;
  ctx.fillStyle = A.gold;
  ctx.fillRect(LEFT, y, RIGHT - LEFT, 2);
  ctx.restore();
}

/** "And N more …" under a list, when some didn't fit. */
function andMore(ctx, layout, y, more, things) {
  if (more <= 0) return;
  ctx.fillStyle = A.muted;
  fittedText(ctx, `And ${count(more)} more ${things}.`, { x: layout.width / 2, y, width: layout.width - 200, max: 32, min: 22, family: 'Gelasio', weight: 'italic 400' });
}

/**
 * How much bigger a short list is drawn (1 to 1.35), so it fills more of its room rather than
 * floating in a band of empty paper (19 Dec 2026): a list whose `height` would leave the room from
 * `top` more than half empty grows, at most to 1.35 times its size.
 */
const listScale = (layout, top, height) => Math.min(1.35, Math.max(1, (layout.contentBottom - top) / (height * 1.6)));

/** Where a block `height` tall starts, in the middle of the room from `top` to the room's foot. */
const centred = (layout, top, height) => top + Math.max(0, (layout.contentBottom - top - height) / 2);

/** How many rows fit in the room from `top`, keeping one row's room for "and more" when some won't. */
const rowsThatFit = (layout, top, total, rowHeight = ROW_HEIGHT, reserve = 0) => {
  const room = Math.max(1, Math.floor((layout.contentBottom - top - reserve) / rowHeight));
  return total > room ? Math.max(1, room - 1) : room;
};

// The cover: the map's name, the year (or the age) big with a gold rule, the greeting, then the
// year's places on the world and its numbers in the middle of the room left
function drawCover(ctx, layout, { recap, card, occasion, age, shownMap, marked, splitUk, colours }) {
  const middle = layout.width / 2;
  const birthday = occasion?.kind === 'birthday';
  const yearY = layout.kickerY + (birthday ? 150 : 250);
  // The kicker as the card's (no title or rule over the year: the year is the title)
  ctx.fillStyle = A.goldInk;
  if ('letterSpacing' in ctx) ctx.letterSpacing = '6px';
  fittedText(ctx, String(card.kicker).toUpperCase(), { x: middle, y: layout.kickerY, width: layout.width - 200, max: 28, min: 18, family: 'Gelasio', weight: '700' });
  if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
  ctx.fillStyle = A.navy;
  if (birthday) {
    fittedText(ctx, `My year at ${age}`, { x: middle, y: yearY, width: layout.width - 180, max: 130, min: 60, family: 'Gelasio', weight: '700' });
  } else {
    fittedText(ctx, String(recap.year), { x: middle, y: yearY, width: layout.width - 180, max: 280, min: 120, family: 'Gelasio', weight: '700' });
  }
  ctx.fillStyle = A.gold;
  ctx.fillRect(middle - 70, yearY + 44, 140, 3);
  const greeting = birthday
    ? `Happy birthday${occasion.name ? `, ${occasion.name}` : ''}!`
    : occasion?.kind === 'newYear'
      ? 'Happy New Year! Here’s my year in travel.'
      : 'My year in travel';
  ctx.fillStyle = A.goldInk;
  fittedText(ctx, greeting, { x: middle, y: yearY + 116, width: layout.width - 200, max: 42, min: 26, family: 'Gelasio', weight: 'italic 400' });
  const roomTop = yearY + 170;
  const mapHeight = cardMapBox({ layout, top: 0, shownMap, marked }).height;
  const stats = card.stats.slice(0, 3);
  const top = centred(layout, roomTop, mapHeight + (stats.length ? GAP + CARD_STATS_HEIGHT : 0));
  drawCardMap(ctx, { layout, top, shownMap, marked, splitUk, colours, look: CARD_MAP_LOOK });
  if (stats.length) drawCardStats(ctx, { layout, top: top + mapHeight + GAP, stats, max: 100 });
}

// The places: how many, on the map (close up if chosen), the new ones, every name
function drawPlaces(ctx, layout, { recap, map, shownMap, marked, splitUk, colours }) {
  drawCardHeading(ctx, layout, map.name, `${count(recap.countries)} ${word(recap.countries, 'country', 'countries')}`);
  const others = recap.specialPlaces ? `, and ${count(recap.specialPlaces)} special ${word(recap.specialPlaces, 'place', 'places')}` : '';
  const roomTop = subLine(ctx, layout, `On ${count(recap.continents)} ${word(recap.continents, 'continent', 'continents')}${others}.`);
  const width = layout.width - 200;
  const mapHeight = cardMapBox({ layout, top: 0, shownMap, marked }).height;
  ctx.font = font(34, 'Gelasio', '700');
  const fresh = recap.newCountries.length ? textLines(ctx, `New this year: ${joinNames(recap.newCountries.map(countryName))}.`, width, 2) : [];
  const freshHeight = fresh.length ? fresh.length * 46 + 14 : 0;
  ctx.font = font(28, 'Gelasio', 'italic 400');
  const roomForNames = Math.max(0, Math.floor((layout.contentBottom - roomTop - mapHeight - GAP - freshHeight) / 40));
  const names = roomForNames ? nameLines(ctx, namesOf(marked), width, roomForNames) : [];
  const textHeight = freshHeight + names.length * 40;
  const top = centred(layout, roomTop, mapHeight + (textHeight ? GAP : 0) + textHeight);
  drawCardMap(ctx, { layout, top, shownMap, marked, splitUk, colours, look: CARD_MAP_LOOK });
  let y = top + mapHeight + GAP + 30;
  ctx.fillStyle = A.navy;
  ctx.font = font(34, 'Gelasio', '700');
  fresh.forEach((line) => {
    ctx.fillText(line, layout.width / 2, y);
    y += 46;
  });
  if (fresh.length) y += 14;
  ctx.fillStyle = A.muted;
  ctx.font = font(28, 'Gelasio', 'italic 400');
  names.forEach((line, i) => ctx.fillText(line, layout.width / 2, y + i * 40));
}

// The photos: how many, and the countries with the most, each a bar in its pastel
function drawPhotos(ctx, layout, { recap, map }) {
  drawCardHeading(ctx, layout, map.name, `${count(recap.photos)} ${word(recap.photos, 'photo', 'photos')}`);
  const roomTop = subLine(ctx, layout, recap.videos ? `And ${count(recap.videos)} ${word(recap.videos, 'video', 'videos')}.` : '');
  const top = recap.topCountries || [];
  if (!top.length) return;
  const most = Math.max(...top.map((entry) => entry.photos), 1);
  const k = listScale(layout, roomTop, 70 + top.length * BAR_ROW_HEIGHT);
  let y = centred(layout, roomTop, (70 + top.length * BAR_ROW_HEIGHT) * k) + 28 * k;
  listHeading(ctx, 'Most of them in', y);
  y += 110 * k;
  for (const entry of top) {
    ctx.fillStyle = A.navy;
    leftText(ctx, countryName(entry.countryCode), { y, width: RIGHT - LEFT - 220, max: Math.round(44 * k) });
    ctx.textAlign = 'right';
    fittedText(ctx, count(entry.photos), { x: RIGHT, y, width: 200, max: Math.round(64 * k), min: 32, family: 'Gelasio', weight: '700' });
    ctx.textAlign = 'center';
    // The bar, under its name (clear of a figure dipping below the line), as long as its share
    // of the most, its ends round, a gold edge
    const barWidth = Math.max(36, ((RIGHT - LEFT) * entry.photos) / most);
    const barHeight = 34 * k;
    roundedRectPath(ctx, LEFT, y + 30 * k, barWidth, barHeight, barHeight / 2);
    ctx.fillStyle = C.visits[pastelNumberFor(entry.countryCode) - 1] ?? C.visits[0];
    ctx.fill();
    ctx.strokeStyle = A.gold;
    ctx.lineWidth = 2;
    ctx.stroke();
    y += BAR_ROW_HEIGHT * k;
  }
}

/** A small passport stamp: a double ring in the gold with a star in it. */
function drawStampMark(ctx, x, y, r) {
  ctx.strokeStyle = A.gold;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(x, y, r * 0.74, 0, Math.PI * 2);
  ctx.stroke();
  ctx.fillStyle = A.goldInk;
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const angle = -Math.PI / 2 + (i * Math.PI) / 5;
    const radius = i % 2 ? r * 0.2 : r * 0.48;
    if (i) ctx.lineTo(x + Math.cos(angle) * radius, y + Math.sin(angle) * radius);
    else ctx.moveTo(x + Math.cos(angle) * radius, y + Math.sin(angle) * radius);
  }
  ctx.closePath();
  ctx.fill();
}

// The landmarks stamped: how many, then each with its country, a stamp beside it
function drawStamps(ctx, layout, { recap, map }) {
  const stamps = recap.stamps || { count: 0, landmarks: [] };
  drawCardHeading(ctx, layout, map.name, `${count(stamps.count)} ${word(stamps.count, 'landmark', 'landmarks')} stamped`);
  const roomTop = subLine(ctx, layout, 'New stamps in my passport');
  const fits = rowsThatFit(layout, roomTop, stamps.landmarks.length);
  const shown = stamps.landmarks.slice(0, fits);
  const more = stamps.count - shown.length;
  const height = shown.length * ROW_HEIGHT + (more > 0 ? ROW_HEIGHT / 2 : 0);
  const k = listScale(layout, roomTop, height);
  const row = ROW_HEIGHT * k;
  const indent = 100 * k;
  let y = centred(layout, roomTop, height * k) + 52 * k;
  shown.forEach((landmark, i) => {
    if (i) rowRule(ctx, y - 59 * k);
    drawStampMark(ctx, LEFT + 34 * k, y - 4 * k, 36 * k);
    ctx.fillStyle = A.navy;
    leftText(ctx, landmark.name, { x: LEFT + indent, y: y - 10 * k, width: RIGHT - LEFT - indent, max: Math.round(36 * k) });
    ctx.fillStyle = A.muted;
    leftText(ctx, countryName(landmark.countryCode), { x: LEFT + indent, y: y + 30 * k, width: RIGHT - LEFT - indent, max: Math.round(26 * k), weight: 'italic 400' });
    y += row;
  });
  andMore(ctx, layout, y - 30 * k, more, word(more, 'landmark', 'landmarks'));
}

// The trips and moments: how many, each trip with its days, and the moments' count
function drawTrips(ctx, layout, { recap, map }) {
  const trips = recap.trips || [];
  const parts = [
    trips.length ? `${count(trips.length)} ${word(trips.length, 'trip', 'trips')}` : null,
    recap.moments ? `${count(recap.moments)} ${word(recap.moments, 'moment', 'moments')}` : null,
  ].filter(Boolean);
  drawCardHeading(ctx, layout, map.name, parts.join(' and '));
  const roomTop = layout.contentTop;
  // Room for the moments' line at the foot
  const momentsHeight = recap.moments ? 70 : 0;
  const fits = rowsThatFit(layout, roomTop, trips.length, ROW_HEIGHT, momentsHeight);
  const shown = trips.slice(0, fits);
  const more = trips.length - shown.length;
  const height = shown.length * ROW_HEIGHT + (more > 0 ? ROW_HEIGHT / 2 : 0) + momentsHeight;
  const k = listScale(layout, roomTop, height);
  let y = centred(layout, roomTop, height * k) + 52 * k;
  shown.forEach((trip, i) => {
    if (i) rowRule(ctx, y - 59 * k);
    ctx.fillStyle = A.navy;
    leftText(ctx, trip.title, { y: y - 10 * k, max: Math.round(38 * k) });
    const dates = tripDatesOf(trip);
    if (dates) {
      ctx.fillStyle = A.muted;
      leftText(ctx, dates, { y: y + 32 * k, max: Math.round(28 * k), weight: 'italic 400' });
    }
    y += ROW_HEIGHT * k;
  });
  andMore(ctx, layout, y - 30 * k, more, word(more, 'trip', 'trips'));
  if (recap.moments) {
    // Under the list (and its "and more"), never past the room's foot
    ctx.fillStyle = A.goldInk;
    fittedText(ctx, `And ${count(recap.moments)} ${word(recap.moments, 'moment', 'moments')} on my map’s timeline.`, {
      x: layout.width / 2,
      y: Math.min(y + (more > 0 ? 50 : -10) * k, layout.contentBottom - 10),
      width: layout.width - 200,
      max: Math.round(32 * k),
      min: 22,
      family: 'Gelasio',
      weight: 'italic 400',
    });
  }
}

const DRAWERS = { cover: drawCover, places: drawPlaces, photos: drawPhotos, stamps: drawStamps, trips: drawTrips };

/**
 * One slide of a recap as a story (`kind`: recapSlides' cover, places, photos, stamps, trips or
 * share). `map` (its name, `splitUk`), `design` (the shown design, or null), `occasion` (a look
 * back's: `{ kind: 'newYear' }` or `{ kind: 'birthday', name }`), `closeUp` (the places' map,
 * and the year's card's, close up: the owner's choice on the last slide) and `age` (the year
 * since a birthday's) as the dialog has them. -> a PNG blob
 */
export async function drawRecapStory(kind, { recap, map, design = null, occasion = null, closeUp = false, age = null }) {
  const card = recapCardOptions(recap, map, design, { closeUp, age });
  if (kind === 'share' || !DRAWERS[kind]) return drawShareCard({ ...card, format: 'story' });
  const layout = cardLayout('story');
  const withMap = kind === 'cover' || kind === 'places';
  const [, shownMap] = await Promise.all([loadFonts(), withMap ? cardMap(recap.places, kind === 'places' && closeUp ? 'fit' : 'world', { splitUk: Boolean(map.splitUk) }) : null]);
  const { canvas, ctx } = cardCanvas(layout);
  drawCardPaper(ctx, layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  DRAWERS[kind](ctx, layout, {
    recap,
    map,
    card: { ...card, kicker: map.name },
    occasion,
    age,
    shownMap,
    marked: new Set(recap.places),
    splitUk: Boolean(map.splitUk),
    colours: cleanCountryColours(design?.countries ?? null),
  });
  drawCardSite(ctx, layout);
  return canvasPng(canvas);
}

/**
 * Every slide of a recap as a story, in order, drawn one after another: `[{ kind, blob,
 * fileName, label }]` (`label` what it shows, for its description).
 */
export async function drawRecapStories(options) {
  const card = recapCardOptions(options.recap, options.map, options.design ?? null, { closeUp: options.closeUp, age: options.age ?? null });
  const stories = [];
  // The year in numbers has no story of its own: the year's card carries its numbers
  const slides = recapSlides(options.recap).filter((kind) => kind !== 'stats');
  for (const [i, kind] of slides.entries()) {
    const blob = await drawRecapStory(kind, options);
    stories.push({ kind, blob, fileName: storyFileName(card.fileName, i), label: STORY_NAMES[kind] ?? kind });
  }
  return stories;
}
