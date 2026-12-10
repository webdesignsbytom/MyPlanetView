// Videos for TikTok, Reels and Shorts (10 Dec 2026, job 8; docs/design/site-design.md "Travel
// videos"): three, each worked out from the map before a frame is drawn. The map reveal fills the
// world in country by country in the order visited; the photo slideshow plays the photos in the
// order taken, each country's poster before its photos; the passport is flicked through page by
// page, its stamps landing. Each is 1080 × 1920 at 30 frames a second, 10 to 30 seconds long,
// never a hidden photo (videoPhotos; the passport is read as a viewer sees it). Pure.
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { countsAsVisited } from '@/utils/map/visitStatus';
import { countedCountryCodes } from '@/utils/map/ukNations';
import { isSpecialPlace } from '@/utils/map/specialPlaces';
import { stringsOfKind } from '@/utils/map/mapStrings';
import { passportPageOrder } from '@/utils/passport/passportOrder';

export const VIDEO_WIDTH = 1080;
export const VIDEO_HEIGHT = 1920;
export const VIDEO_FPS = 30;
export const MIN_SECONDS = 10;
export const MAX_SECONDS = 30;

export const VIDEO_KINDS = Object.freeze([
  Object.freeze({ id: 'reveal', name: 'Map reveal', blurb: 'Your map filling in, country by country, in the order you went.' }),
  Object.freeze({ id: 'slideshow', name: 'Photo slideshow', blurb: 'Your photos in the order taken, each country’s poster before its photos.' }),
  Object.freeze({ id: 'passport', name: 'Passport', blurb: 'Your passport flicked through, page by page, the stamps landing.' }),
]);
export const videoKind = (id) => VIDEO_KINDS.find((kind) => kind.id === id) ?? VIDEO_KINDS[0];

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

/** How many frames a video of `seconds` has. */
export const frameCount = (seconds, fps = VIDEO_FPS) => Math.max(1, Math.round(seconds * fps));

/** How far through a part starting at `start` and lasting `length` the moment `t` is, 0 to 1. */
export const progressOf = (t, start, length) => (length > 0 ? clamp((t - start) / length, 0, 1) : t >= start ? 1 : 0);

// The map reveal: a moment on the empty map, a step a place, then the total held
export const REVEAL_INTRO = 1.5;
export const REVEAL_STEP = 1;
export const REVEAL_OUTRO = 3;

/**
 * The places the reveal colours in: every one visited or lived in, in the passport's order (the
 * first visit's day, else the day it was marked; on one day, the order marked), each with the
 * year it was first visited (`year`, or null) and the running count of countries (`count`: the
 * UK's nations one each, regions and special places none, as the map's stats count them).
 * @param {{ countryCode, status, firstVisitedOn, markedAt }[]} visits the map's
 */
export function revealPlaces(visits, { splitUk = false } = {}) {
  const rows = new Map((visits || []).filter((v) => countsAsVisited(v.status) && COUNTRY_BY_CODE[v.countryCode]).map((v) => [v.countryCode, v]));
  const order = passportPageOrder(rows.keys(), {
    enteredOn: (code) => rows.get(code)?.firstVisitedOn ?? null,
    markedAt: (code) => rows.get(code)?.markedAt ?? null,
  });
  const seen = [];
  return order.map((code) => {
    seen.push(code);
    const visit = rows.get(code);
    const year = /^\d{4}/.exec(visit.firstVisitedOn ?? '')?.[0];
    return { code, status: visit.status, year: year ? Number(year) : null, count: countedCountryCodes(seen.filter((c) => !isSpecialPlace(c)), splitUk).length };
  });
}

/**
 * When each place is reached: `{ seconds, intro, outroAt, step, events: [{ code, at, count, year,
 * status }] }`. Its length follows the places (a second each, with the intro and the total), from
 * 10 to 30 seconds; `seconds` asks for a length of its own (the tests' short videos), the intro
 * and the total shrinking to fit.
 */
export function revealTimeline(places, { seconds } = {}) {
  const n = places.length;
  const total = seconds > 0 ? seconds : clamp(REVEAL_INTRO + n * REVEAL_STEP + REVEAL_OUTRO, MIN_SECONDS, MAX_SECONDS);
  const intro = Math.min(REVEAL_INTRO, total * 0.1);
  const outro = Math.min(REVEAL_OUTRO, total * 0.2);
  const step = n ? (total - intro - outro) / n : 0;
  return {
    seconds: total,
    intro,
    outroAt: total - outro,
    step,
    events: places.map((place, i) => ({ ...place, at: intro + i * step })),
  };
}

/**
 * The map's strings between places been to, each drawn from the end reached first to the other
 * as the second is reached: `[{ from, to, at }]` (`from` the earlier). Strings to a place the
 * reveal doesn't reach are left out.
 */
export function revealStrings(strings, timeline) {
  const atOf = new Map(timeline.events.map((event) => [event.code, event.at]));
  return stringsOfKind(strings, 'VISITED').flatMap((string) => {
    const a = atOf.get(string.from);
    const b = atOf.get(string.to);
    if (a === undefined || b === undefined) return [];
    return [a <= b ? { from: string.from, to: string.to, at: b } : { from: string.to, to: string.from, at: a }];
  });
}

// The photo slideshow: a title card, then each country's poster and its photos, then the end card
export const SLIDE_INTRO_SECONDS = 2;
export const SLIDE_TITLE_SECONDS = 1.5;
export const SLIDE_PHOTO_SECONDS = 2.5;
export const SLIDE_END_SECONDS = 3;
export const MAX_VIDEO_PHOTOS = 10;

/** The photos a video may show: never a hidden one or a video, only those with a picture to draw. */
export const videoPhotos = (photos) =>
  (photos || []).filter((photo) => photo && !photo.hidden && (photo.kind ?? 'PHOTO') === 'PHOTO' && (photo.displayUrl || photo.thumbUrl));

/** `count` items spread evenly through `list`, its first and last among them, in its order. */
export function spreadEvenly(list, count) {
  if (count >= list.length) return [...list];
  if (count <= 0) return [];
  if (count === 1) return [list[0]];
  const picked = [];
  for (let i = 0; i < count; i++) picked.push(list[Math.round((i * (list.length - 1)) / (count - 1))]);
  return picked;
}

// The slides for these photos, each its natural length: a poster card whenever the country changes
function slidesFor(photos) {
  const slides = [{ kind: 'intro', seconds: SLIDE_INTRO_SECONDS }];
  let country = null;
  for (const photo of photos) {
    if (photo.countryCode && photo.countryCode !== country) slides.push({ kind: 'title', countryCode: photo.countryCode, seconds: SLIDE_TITLE_SECONDS });
    country = photo.countryCode || country;
    slides.push({ kind: 'photo', photo, seconds: SLIDE_PHOTO_SECONDS });
  }
  slides.push({ kind: 'end', seconds: SLIDE_END_SECONDS });
  return slides;
}
const lengthOf = (slides) => slides.reduce((sum, slide) => sum + slide.seconds, 0);

/**
 * The slideshow's slides: `{ seconds, photos, countries, slides: [{ kind, at, seconds, photo?,
 * countryCode? }] }`. `photos` the map's in the order taken; at most `max`, spread evenly through
 * them, fewer while the video would run past 30 seconds; every slide stretched or shortened in
 * step to make 10 to 30 seconds (or `seconds`, asked for).
 */
export function slideshowPlan(photos, { seconds, max = MAX_VIDEO_PHOTOS } = {}) {
  const usable = videoPhotos(photos);
  let picked = spreadEvenly(usable, max);
  let slides = slidesFor(picked);
  while (picked.length > 1 && lengthOf(slides) > MAX_SECONDS) {
    picked = spreadEvenly(usable, picked.length - 1);
    slides = slidesFor(picked);
  }
  const natural = lengthOf(slides);
  const total = seconds > 0 ? seconds : clamp(natural, MIN_SECONDS, MAX_SECONDS);
  let at = 0;
  const timed = slides.map((slide) => {
    const length = (slide.seconds * total) / natural;
    const out = { ...slide, at, seconds: length };
    at += length;
    return out;
  });
  return { seconds: total, photos: picked, countries: new Set(picked.map((p) => p.countryCode).filter(Boolean)).size, slides: timed };
}

/** The slide showing at `t`, and the one before it (for the cross-fade): `{ slide, index, previous }`. */
export function slideAt(slides, t) {
  let index = 0;
  while (index < slides.length - 1 && slides[index + 1].at <= t) index += 1;
  return { slide: slides[index], index, previous: index > 0 ? slides[index - 1] : null };
}

// The passport: the cover, its opening, each page with its stamps landing, then the totals
export const PASSPORT_COVER_SECONDS = 1.6;
export const PASSPORT_OPEN_SECONDS = 0.7;
export const PASSPORT_PAGE_SECONDS = 2.2;
export const PASSPORT_MIN_PAGE_SECONDS = 0.6;
export const PASSPORT_END_SECONDS = 3;
// The landmark stamps a page shows (the rest are counted under them)
export const STAMPS_A_PAGE = 4;

/**
 * The passport flicked through: `{ seconds, cover, open, end, pages: [{ page, at, seconds,
 * entryAt, turnAt, stamps: [{ stamp, at }], more }], hidden }`. Every page (the API's order: as
 * visited) a little over 2 seconds, fewer and faster down to 0.6 seconds while the video would run
 * past 30; `hidden` the pages that didn't fit. Each page's entry stamp lands first, then up to four
 * landmark stamps one after another; the page turns in its last fifth.
 */
export function passportPlan(passport, { seconds } = {}) {
  const all = (passport?.pages || []).filter((page) => page.status || page.stamps?.length);
  const fixed = PASSPORT_COVER_SECONDS + PASSPORT_OPEN_SECONDS + PASSPORT_END_SECONDS;
  const total = seconds > 0 ? seconds : clamp(fixed + all.length * PASSPORT_PAGE_SECONDS, MIN_SECONDS, MAX_SECONDS);
  // A short length asked for shrinks the cover, its opening and the totals with it
  const shrink = seconds > 0 ? Math.min(1, (total * 0.4) / fixed) : 1;
  const cover = PASSPORT_COVER_SECONDS * shrink;
  const open = PASSPORT_OPEN_SECONDS * shrink;
  const end = PASSPORT_END_SECONDS * shrink;
  const room = total - cover - open - end;
  const fits = seconds > 0 ? all.length : Math.min(all.length, Math.max(1, Math.floor(room / PASSPORT_MIN_PAGE_SECONDS)));
  const shown = all.slice(0, fits);
  const pageSeconds = shown.length ? room / shown.length : 0;
  const pages = shown.map((page, i) => {
    const at = cover + open + i * pageSeconds;
    const stamps = (page.stamps || []).slice(0, STAMPS_A_PAGE);
    // The landings share the first three quarters of the page's time, the entry stamp first
    const gap = (pageSeconds * 0.6) / (stamps.length + 1);
    return {
      page,
      at,
      seconds: pageSeconds,
      entryAt: at + pageSeconds * 0.08,
      stamps: stamps.map((stamp, j) => ({ stamp, at: at + pageSeconds * 0.08 + gap * (j + 1) })),
      more: Math.max(0, (page.stamps?.length ?? 0) - stamps.length),
      turnAt: at + pageSeconds * 0.8,
    };
  });
  return {
    seconds: total,
    cover: { at: 0, seconds: cover },
    open: { at: cover, seconds: open },
    pages,
    end: { at: total - end, seconds: end },
    hidden: all.length - shown.length,
  };
}

/** The file a video is saved as: `my-planet-view-<kind>.mp4` (or `.webm`). */
export const videoFileName = (kind, extension = 'mp4') =>
  `my-planet-view-${{ reveal: 'map-reveal', slideshow: 'photos', passport: 'passport' }[kind] ?? 'video'}.${extension}`;
