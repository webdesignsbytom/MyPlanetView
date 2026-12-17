// "Your year in travel" as stories (10 Dec 2026, job 7): one story-shaped picture (1080 × 1920)
// for each of the recap's slides (recapSlides), to post one after another: the cover, the
// places on the map, the photos' numbers, the landmarks stamped, the trips and moments, and the
// year's card. In the share card's look and drawing (utils/shareCard/drawShareCard.js), its
// words clear of a story's top and bottom bands (cardLayout). As every share picture, never a
// photo: the counts, the places and the names.
import { SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { countryName } from '@/utils/map/countries';
import { cleanCountryColours } from '@/utils/map/mapDesign';
import { joinNames } from '@/utils/map/travellerNames';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import {
  canvasPng,
  cardCanvas,
  cardLayout,
  cardMap,
  drawCardFrame,
  drawCardMap,
  drawKicker,
  drawShareCard,
  drawSiteStrip,
  drawTitle,
  fittedText,
  font,
  loadFonts,
  nameLines,
  namesOf,
  textLines,
} from '@/utils/shareCard/drawShareCard';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { recapCardOptions, recapSlides } from './recap';

const count = (n) => Number(n || 0).toLocaleString('en-GB');
const word = (n, one, many) => (n === 1 ? one : many);

// The left and right edges of a story's lists and bars
const LEFT = 120;
const RIGHT = 960;
// A list's row: its name and a line under it
const ROW_HEIGHT = 110;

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

/** `text` in Poppins, from `x` (left-aligned), cut to `width`. */
function leftText(ctx, text, { x = LEFT, y, width = RIGHT - LEFT, max, min = 20, weight = '600' }) {
  ctx.textAlign = 'left';
  fittedText(ctx, text, { x, y, width, max, min, family: 'Poppins', weight });
  ctx.textAlign = 'center';
}

/** A line of words under the title, in the brown. */
function subLine(ctx, layout, text) {
  ctx.fillStyle = C.brown;
  fittedText(ctx, text, { x: layout.width / 2, y: layout.titleY + 64, width: layout.width - 180, max: 34, min: 22, family: 'Poppins', weight: '500' });
}

/** "And N more." under a list, when some didn't fit. */
function andMore(ctx, layout, y, more, things) {
  if (more <= 0) return;
  ctx.fillStyle = C.ink;
  fittedText(ctx, `And ${count(more)} more ${things}.`, { x: layout.width / 2, y, width: layout.width - 180, max: 32, min: 22, family: 'Poppins', weight: '500' });
}

/** How many rows of ROW_HEIGHT fit from `top` to the room's foot, keeping one line for "and more". */
const rowsThatFit = (layout, top, total) => {
  const room = Math.max(1, Math.floor((layout.roomBottom - top) / ROW_HEIGHT));
  return total > room ? room - 1 : room;
};

// The cover: the year (or the age) big, the greeting, the year's places on the world, its numbers
function drawCover(ctx, layout, { recap, card, occasion, age, shownMap, marked, splitUk, colours }) {
  const middle = layout.width / 2;
  const birthday = occasion?.kind === 'birthday';
  ctx.fillStyle = C.title;
  if (birthday) {
    fittedText(ctx, `My year at ${age}`, { x: middle, y: layout.titleY + 150, width: layout.width - 160, max: 150, min: 60, family: 'TravelFont' });
  } else {
    fittedText(ctx, String(recap.year), { x: middle, y: layout.titleY + 200, width: layout.width - 160, max: 300, min: 120, family: 'TravelFont' });
  }
  const greeting = birthday
    ? `Happy birthday${occasion.name ? `, ${occasion.name}` : ''}!`
    : occasion?.kind === 'newYear'
      ? 'Happy New Year! Here’s my year in travel.'
      : 'My year in travel';
  ctx.fillStyle = C.brown;
  fittedText(ctx, greeting, { x: middle, y: layout.titleY + 290, width: layout.width - 180, max: 40, min: 26, family: 'Poppins', weight: '600' });
  const mapTop = layout.titleY + 340;
  const height = drawCardMap(ctx, { layout, top: mapTop, shownMap, marked, splitUk, colours });
  ctx.fillStyle = C.ink;
  const numbers = card.stats.map((stat) => `${count(stat.value)} ${stat.label}`).join(' · ');
  fittedText(ctx, numbers, { x: middle, y: mapTop + height + 80, width: layout.width - 180, max: 40, min: 24, family: 'Poppins', weight: '600' });
}

// The places: how many, on the map (close up if chosen), the new ones, every name
function drawPlaces(ctx, layout, { recap, shownMap, marked, splitUk, colours }) {
  drawTitle(ctx, layout, `${count(recap.countries)} ${word(recap.countries, 'country', 'countries')}`);
  const others = recap.specialPlaces ? `, and ${count(recap.specialPlaces)} special ${word(recap.specialPlaces, 'place', 'places')}` : '';
  subLine(ctx, layout, `On ${count(recap.continents)} ${word(recap.continents, 'continent', 'continents')}${others}.`);
  const mapTop = layout.mapTop + 50;
  let y = mapTop + drawCardMap(ctx, { layout, top: mapTop, shownMap, marked, splitUk, colours }) + 70;
  const width = layout.width - 180;
  if (recap.newCountries.length) {
    ctx.fillStyle = C.title;
    ctx.font = font(32, 'Poppins', '600');
    const lines = textLines(ctx, `New this year: ${joinNames(recap.newCountries.map(countryName))}.`, width, 2);
    lines.forEach((line) => {
      ctx.fillText(line, layout.width / 2, y);
      y += 44;
    });
    y += 16;
  }
  ctx.fillStyle = C.brown;
  ctx.font = font(28, 'Poppins', '500');
  const room = Math.floor((layout.roomBottom - y + 28) / 40);
  if (room < 1) return;
  nameLines(ctx, namesOf(marked), width, room).forEach((line, i) => ctx.fillText(line, layout.width / 2, y + i * 40));
}

// The photos: how many, and the countries with the most, each a bar in its pastel
function drawPhotos(ctx, layout, { recap }) {
  drawTitle(ctx, layout, `${count(recap.photos)} ${word(recap.photos, 'photo', 'photos')}`);
  if (recap.videos) subLine(ctx, layout, `And ${count(recap.videos)} ${word(recap.videos, 'video', 'videos')}.`);
  const top = recap.topCountries || [];
  if (!top.length) return;
  const most = Math.max(...top.map((entry) => entry.photos), 1);
  let y = layout.mapTop + 140;
  ctx.fillStyle = C.brown;
  leftText(ctx, 'Most of them in', { y, max: 36, weight: '600' });
  y += 110;
  for (const entry of top) {
    ctx.fillStyle = C.ink;
    leftText(ctx, countryName(entry.countryCode), { y, width: RIGHT - LEFT - 220, max: 44 });
    ctx.fillStyle = C.title;
    ctx.textAlign = 'right';
    fittedText(ctx, count(entry.photos), { x: RIGHT, y, width: 200, max: 72, min: 36, family: 'TravelFont' });
    ctx.textAlign = 'center';
    // The bar, under its name, as long as its share of the most
    const barWidth = Math.max(24, ((RIGHT - LEFT) * entry.photos) / most);
    ctx.fillStyle = C.visits[pastelNumberFor(entry.countryCode) - 1] ?? C.visits[0];
    ctx.fillRect(LEFT, y + 28, barWidth, 40);
    ctx.strokeStyle = C.brown;
    ctx.lineWidth = 3;
    ctx.strokeRect(LEFT, y + 28, barWidth, 40);
    y += 190;
  }
}

/** A small passport stamp: a double ring with a star, in the title's red. */
function drawStampMark(ctx, x, y, r) {
  ctx.strokeStyle = C.title;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(x, y, r * 0.74, 0, Math.PI * 2);
  ctx.stroke();
  ctx.fillStyle = C.title;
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
function drawStamps(ctx, layout, { recap }) {
  const stamps = recap.stamps || { count: 0, landmarks: [] };
  drawTitle(ctx, layout, `${count(stamps.count)} ${word(stamps.count, 'landmark', 'landmarks')} stamped`);
  subLine(ctx, layout, 'New stamps in my passport');
  let y = layout.mapTop + 120;
  const fits = rowsThatFit(layout, y - 40, stamps.landmarks.length);
  const shown = stamps.landmarks.slice(0, fits);
  for (const landmark of shown) {
    drawStampMark(ctx, LEFT + 30, y - 14, 34);
    ctx.fillStyle = C.ink;
    leftText(ctx, landmark.name, { x: LEFT + 90, y, width: RIGHT - LEFT - 90, max: 36 });
    ctx.fillStyle = C.brown;
    leftText(ctx, countryName(landmark.countryCode), { x: LEFT + 90, y: y + 40, width: RIGHT - LEFT - 90, max: 26, weight: '500' });
    y += ROW_HEIGHT;
  }
  andMore(ctx, layout, y, stamps.count - shown.length, word(stamps.count - shown.length, 'landmark', 'landmarks'));
}

// The trips and moments: how many, each trip with its days, and the moments' count
function drawTrips(ctx, layout, { recap }) {
  const trips = recap.trips || [];
  const parts = [
    trips.length ? `${count(trips.length)} ${word(trips.length, 'trip', 'trips')}` : null,
    recap.moments ? `${count(recap.moments)} ${word(recap.moments, 'moment', 'moments')}` : null,
  ].filter(Boolean);
  drawTitle(ctx, layout, parts.join(' and '));
  let y = layout.mapTop + 100;
  // Room for the moments' line at the foot
  const listBottom = recap.moments ? { ...layout, roomBottom: layout.roomBottom - 70 } : layout;
  const fits = rowsThatFit(listBottom, y - 40, trips.length);
  const shown = trips.slice(0, fits);
  for (const trip of shown) {
    ctx.fillStyle = C.ink;
    leftText(ctx, trip.title, { y, max: 38 });
    const dates = tripDatesOf(trip);
    if (dates) {
      ctx.fillStyle = C.brown;
      leftText(ctx, dates, { y: y + 42, max: 28, weight: '500' });
    }
    y += ROW_HEIGHT;
  }
  const more = trips.length - shown.length;
  andMore(ctx, layout, y, more, word(more, 'trip', 'trips'));
  if (recap.moments) {
    // Under the list (and its "and more"), never past the room's foot
    ctx.fillStyle = C.ink;
    fittedText(ctx, `And ${count(recap.moments)} ${word(recap.moments, 'moment', 'moments')} on my map’s timeline.`, {
      x: layout.width / 2,
      y: Math.min(y + (more > 0 ? 70 : 10), layout.roomBottom - 20),
      width: layout.width - 180,
      max: 32,
      min: 22,
      family: 'Poppins',
      weight: '500',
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
  drawCardFrame(ctx, layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  drawKicker(ctx, layout, map.name);
  DRAWERS[kind](ctx, layout, {
    recap,
    card,
    occasion,
    age,
    shownMap,
    marked: new Set(recap.places),
    splitUk: Boolean(map.splitUk),
    colours: cleanCountryColours(design?.countries ?? null),
  });
  drawSiteStrip(ctx, layout);
  return canvasPng(canvas);
}

/**
 * Every slide of a recap as a story, in order, drawn one after another: `[{ kind, blob,
 * fileName, label }]` (`label` what it shows, for its description).
 */
export async function drawRecapStories(options) {
  const card = recapCardOptions(options.recap, options.map, options.design ?? null, { closeUp: options.closeUp, age: options.age ?? null });
  const stories = [];
  const slides = recapSlides(options.recap);
  for (const [i, kind] of slides.entries()) {
    const blob = await drawRecapStory(kind, options);
    stories.push({ kind, blob, fileName: storyFileName(card.fileName, i), label: STORY_NAMES[kind] ?? kind });
  }
  return stories;
}
