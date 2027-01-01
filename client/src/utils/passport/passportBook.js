// The passport (docs/API.md, "Passport"; docs/FEATURE-PLAN.md, "The passport"): how its
// stamps look, and the order of its pages.
// Utils
import { countryName } from '@/utils/map/countries';
import { formatDay } from '@/utils/functions/dates';
import { plural } from '@/utils/functions/plural';
import { clamp } from '@/utils/functions/numbers';

/**
 * A stable number from a string (FNV-1a, then MurmurHash3's finaliser so every bit depends
 * on every character: FNV's low bits alone gave all of Italy's stamps the same shape), so
 * the same landmark always gets the same stamp.
 */
export function hashOf(text) {
  let hash = 2166136261;
  for (const char of String(text)) {
    hash ^= char.codePointAt(0);
    hash = Math.imul(hash, 16777619);
  }
  hash ^= hash >>> 16;
  hash = Math.imul(hash, 0x85ebca6b);
  hash ^= hash >>> 13;
  hash = Math.imul(hash, 0xc2b2ae35);
  hash ^= hash >>> 16;
  return hash >>> 0;
}

// The cover by the map owner's plan (docs/API.md "Passport": `map.plan`): its class, its
// leather and foil (the passport-* utilities in index.css), and its extras: Business a
// blind-pressed frame, First Class a foil one and gilt page edges
const COVERS = {
  FREE: { label: 'Economy', look: 'passport-economy', frame: null },
  REGULAR: { label: 'Business Class', look: 'passport-business', frame: 'blind' },
  PREMIUM: { label: 'First Class', look: 'passport-first', frame: 'foil' },
};

/** The passport cover for a plan (`map.plan`), Economy's when it's missing. */
export const passportCover = (plan) => COVERS[plan?.id] || COVERS.FREE;

// The colours a cover's leather can be chosen in (26 Nov 2026, the user's wish: "just the cover
// colour"; the lettering became a choice of its own on 27 Nov; docs/API.md "Passport"), the
// server's PASSPORT_COLOURS (server/src/utils/passportCovers.js; a test compares them), each a
// --cover-* token in index.css. Each plan's own is one of them
export const COVER_COLOURS = Object.freeze([
  { id: 'BURGUNDY', label: 'Burgundy', token: '--cover-burgundy' },
  { id: 'NAVY', label: 'Navy', token: '--cover-navy' },
  { id: 'BLACK', label: 'Black', token: '--cover-black' },
  { id: 'GREEN', label: 'Green', token: '--cover-green' },
  { id: 'BLUE', label: 'Blue', token: '--cover-blue' },
  { id: 'TAN', label: 'Tan', token: '--cover-tan' },
  // 19 Dec 2026, the user's wish: "add a pink passport option"
  { id: 'PINK', label: 'Pink', token: '--cover-pink' },
  // 21 Dec 2026, the user's wish: "need 1 more colour for passports"
  { id: 'PURPLE', label: 'Purple', token: '--cover-purple' },
]);
const PLAN_COVER_COLOUR = { FREE: 'BURGUNDY', REGULAR: 'NAVY', PREMIUM: 'BLACK' };

/** The colour a plan's cover comes in, when none is chosen ('BURGUNDY' for Economy). */
export const planCoverColour = (plan) => PLAN_COVER_COLOUR[plan?.id] || PLAN_COVER_COLOUR.FREE;

// Its lettering, the foil stamped on it (27 Nov 2026, the user's wish: "we need an option for
// silver or gold lettering"; bronze on 21 Dec 2026, the user's wish: "i need bronze lettering
// option"), the server's PASSPORT_LETTERINGS (a test compares them): the --foil-gold-*,
// --foil-silver-* or --foil-bronze-* tokens, which Black and white turns grey
export const COVER_LETTERINGS = Object.freeze([
  { id: 'GOLD', label: 'Gold', token: 'gold' },
  { id: 'SILVER', label: 'Silver', token: 'silver' },
  { id: 'BRONZE', label: 'Bronze', token: 'bronze' },
]);
const PLAN_LETTERING = { FREE: 'GOLD', REGULAR: 'SILVER', PREMIUM: 'GOLD' };

/** The lettering a plan's cover comes in, when none is chosen ('SILVER' for Business). */
export const planLettering = (plan) => PLAN_LETTERING[plan?.id] || PLAN_LETTERING.FREE;

/**
 * A cover in a chosen colour (`map.passportColour`) and lettering (`map.passportLettering`): a
 * style setting the board's colour (--board) and the foil's (--foil-light, --foil, --foil-dark)
 * over the plan's; undefined when both are the plan's own. The plan's frame and page edges stay.
 */
export function coverBoard(colour, lettering = null) {
  const board = COVER_COLOURS.find((c) => c.id === colour);
  const foil = COVER_LETTERINGS.find((l) => l.id === lettering);
  if (!board && !foil) return undefined;
  return {
    ...(board ? { '--board': `var(${board.token})` } : {}),
    ...(foil
      ? {
          '--foil-light': `var(--foil-${foil.token}-light)`,
          '--foil': `var(--foil-${foil.token})`,
          '--foil-dark': `var(--foil-${foil.token}-dark)`,
        }
      : {}),
  };
}

// The landmark stamps' shapes (stampShapes.js). The first four were the only ones until 17 Dec
// 2026, when the diamond, hexagon and octagon joined them (the user's wish: "need more landmark
// stamp shapes"). Each shape is a seventh of the stamps, and a stamp that had one of the first
// four keeps it unless it's among the three sevenths that now take a new one
export const STAMP_SHAPES = ['circle', 'oval', 'rectangle', 'triangle', 'diamond', 'hexagon', 'octagon'];
const FIRST_SHAPES = 4;

/** A stamp's shape from its id's hash: a new one for three in seven, else the one it always had. */
export function stampShape(hash) {
  const pick = (hash >>> 20) % STAMP_SHAPES.length;
  return pick < FIRST_SHAPES ? STAMP_SHAPES[hash % FIRST_SHAPES] : STAMP_SHAPES[pick];
}

// Theme inks that read on the passport's cream pages in light and dark mode: red, blue, purple
// and green. The third was a saddle brown (colour9) until 14 Dec 2026 (the user's wishes: "dont
// like having a brown colour option for stamps, change all the brown ones", then "add purple to
// the stamp colours"): purple took its place, so only the stamps that were brown changed
const INKS = ['text-colour6', 'text-colour7', 'text-stamp-purple', 'text-status-good'];

/** A stamp's shape, tilt (−10° to 10°) and ink, from its landmark's (or country's) id. */
export function stampLook(id) {
  const hash = hashOf(id);
  return {
    shape: stampShape(hash),
    tilt: ((hash >>> 4) % 21) - 10,
    ink: INKS[(hash >>> 9) % INKS.length],
  };
}

/** A stamp's date as a rubber stamp prints it: "12 APR 2019". */
export const stampDate = (value) => (value ? formatDay(value).toUpperCase() : '');

/**
 * The book's pages, in order: the cover, the travellers' pages, a visa page per country (in
 * the API's order: first visited first), and the totals at the back. Each is `{ key, kind,
 * label, page?, travellers? }`; `label` names it in the page list.
 * Everyone on the map is in the one book, each on a page of their own, in the API's order (the
 * owner and co-owners first; 29 Nov 2026, the user's wish: "parents on the first pages and
 * children on as many pages as needed"): `perLeaf` travellers a leaf, 2 on a wide screen's
 * spread (a page each), 1 on a phone. A map with none has one empty travellers page.
 * The pets' pages follow (1 Jan 2027, the user's wish: "Add a pet to the passport"), `perLeaf`
 * pets a leaf in the order they were added (`{ kind: 'pets', pets }`); no pets, no page.
 */
export function bookLeaves(passport, { perLeaf = 2 } = {}) {
  const inGroups = (list) => {
    const groups = [];
    for (let i = 0; i < list.length; i += perLeaf) groups.push(list.slice(i, i + perLeaf));
    return groups;
  };
  const groups = inGroups(passport.travellers ?? []);
  const travellerLeaves = groups.length
    ? groups.map((group) => ({ key: `travellers-${group[0].id}`, kind: 'travellers', label: group.map((t) => t.name).join(' and '), travellers: group }))
    : [{ key: 'travellers', kind: 'travellers', label: 'Travellers', travellers: [] }];
  const petLeaves = inGroups(passport.pets ?? []).map((group) => ({ key: `pets-${group[0].id}`, kind: 'pets', label: group.map((p) => p.name).join(' and '), pets: group }));
  return [
    { key: 'cover', kind: 'cover', label: 'Cover' },
    ...travellerLeaves,
    ...petLeaves,
    ...passport.pages.map((page) => ({ key: `visa-${page.countryCode}`, kind: 'visa', label: countryName(page.countryCode), page })),
    { key: 'totals', kind: 'totals', label: 'Totals' },
  ];
}

/** The index of a place's visa page among the book's leaves, or -1 (none, or no place). */
export const visaLeafIndex = (leaves, countryCode) =>
  countryCode ? leaves.findIndex((leaf) => leaf.kind === 'visa' && leaf.page.countryCode === countryCode) : -1;

// The book's height on a wide screen, in pixels (26 Nov 2026, the audit: a 40rem book under
// the page's title card went under its page bar on a 1440×900 screen, the cover's foot
// hidden until a scroll, and on a 720-pixel screen the book and bar never fitted at all)
export const BOOK_MAX_PX = 640; // 40rem, as it was
export const BOOK_MIN_PX = 448; // 28rem: smaller, a spread's pages get cramped
const BOOK_GAP_PX = 16; // between the book and its bar (gap-4)
const BAR_MARGIN_PX = 8; // room left under the bar, and over the book, once scrolled to
// The book is this much taller than the room on the first view (27 Nov 2026, the user's wish:
// on a laptop it looked short, a real passport's page being taller than wide, as on a phone),
// so its foot shows with a little scroll
export const BOOK_TALLER = 1.1;

/**
 * BOOK_TALLER times as tall as would fit between the book's top (`top`, from the page's top)
 * and the screen's foot with its page bar (`bar` tall, under the book) on the first view,
 * between BOOK_MIN_PX and BOOK_MAX_PX; and never so tall that, scrolled to, the book and its
 * bar don't both fit on a `viewport`-tall screen. A screen too short for both at BOOK_MIN_PX (a
 * phone held sideways) keeps the book at BOOK_MIN_PX, the page scrolling on to its bar (8 Dec
 * 2026, the user's report: squeezed to fit, the closed cover ran down over the bar and the
 * cards under it, its words needing about 425 pixels).
 * Taller where the travellers' pages need it (`need`, the tallest of them, measured), as far
 * as book and bar still fit once scrolled to, past BOOK_MAX_PX too (11 Dec 2026, the user's
 * wish: "make the passport a little taller so the person pages dont need to scroll", then
 * "its too tall now with loads of blank space" at a fixed 42rem: the pages need what their
 * travellers' details take, about 600 pixels with no date of birth or home, 648 with both).
 */
export function bookFitHeight({ viewport, top, bar, need = 0 }) {
  const room = viewport - bar - BOOK_GAP_PX - BAR_MARGIN_PX;
  const fits = room - BAR_MARGIN_PX;
  const most = clamp(fits, BOOK_MIN_PX, BOOK_MAX_PX);
  const firstView = (room - top) * BOOK_TALLER;
  const usual = Math.max(BOOK_MIN_PX, Math.min(most, firstView));
  return Math.round(Math.max(usual, Math.min(need, fits)));
}

// Phones (19 Dec 2026, the user's wish: "the passports first page needs to fit in the screen on
// the phones ... if we need to make stuff smaller on very small phones we can do that also. other
// pages can scroll but the cover and this first page need to fit on screen")
export const PASSPORT_SHAPE = 125 / 88; // a passport's height over its width, 88 × 125 mm
export const PHONE_BOOK_MIN_PX = 420; // the closed cover's words need about this
// A travellers' page too tall for the book is drawn smaller to fit, down to the last of these.
// Drawn smaller, its words have more room across and wrap less, so it's shorter than its
// full-size height scaled: the book measures it laid out at each of these (PassportLeaf's
// `measureZoom`) and draws it at the largest that fits.
export const PAGE_ZOOM_STEPS = [0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6];
export const PAGE_ZOOM_MIN = PAGE_ZOOM_STEPS[PAGE_ZOOM_STEPS.length - 1];
// Before a page is drawn smaller than this, the book takes the whole screen, its page bar a
// scroll below it
export const PAGE_ZOOM_WITH_BAR = 0.85;
const SAFE_PX = 1; // room for rounding

/**
 * How much smaller a travellers' page is drawn to fit a book `height` tall. `need` is the whole
 * page's height at full size, `content` the part drawn smaller (its words and photos; the
 * running head, page number and edges keep their size), `steps` that part's height laid out for
 * each of PAGE_ZOOM_STEPS ({ zoom, content }, at full size), all measured. 1 when it fits; else
 * the largest step that fits, or the full-size layout scaled down exactly to fit where that's
 * larger (it can only be shorter laid out for that zoom); never under PAGE_ZOOM_MIN (below that
 * it scrolls).
 */
export function pageZoom({ need, content, steps = [] }, height) {
  if (!need || need <= height || !content) return 1;
  const chrome = need - content;
  const room = height - chrome - SAFE_PX;
  const scaled = Math.floor((room / content) * 1000) / 1000;
  const fitting = steps.filter((step) => step.content * step.zoom <= room).map((step) => step.zoom);
  return Math.min(1, Math.max(PAGE_ZOOM_MIN, scaled, ...fitting));
}

/**
 * The book's height on a phone, and each travellers' page's zoom (pageZoom), by its leaf's key.
 * The book is a passport's shape at the screen's width (`width`), and taller where the
 * travellers' pages need it (`pages`: { key, need, content }, measured), as far as book and bar
 * (`bar` tall) both fit on a `viewport`-tall screen once scrolled to; a page that still doesn't
 * fit is drawn smaller. When that would take it under PAGE_ZOOM_WITH_BAR (a small phone), the
 * book may take the whole screen instead, the bar a scroll below. Never under PHONE_BOOK_MIN_PX
 * (a phone held sideways: the page scrolls on to the book's foot, and as the book can't fit the
 * screen anyway, its pages aren't drawn smaller: they scroll inside it, as on 8 Dec 2026).
 */
export function phoneBookFit({ viewport, bar, width, pages = [] }) {
  const shape = Math.round(width * PASSPORT_SHAPE);
  const wanted = Math.max(shape, ...pages.map((page) => page.need || 0));
  const withBar = viewport - bar - BOOK_GAP_PX - 2 * BAR_MARGIN_PX;
  const alone = viewport - 2 * BAR_MARGIN_PX;
  const heightIn = (room) => Math.round(Math.max(PHONE_BOOK_MIN_PX, Math.min(wanted, room)));
  const smallest = (height) => Math.min(1, ...pages.map((page) => pageZoom(page, height)));
  let height = heightIn(withBar);
  if (smallest(height) < PAGE_ZOOM_WITH_BAR) height = heightIn(alone);
  const zooms = {};
  if (height > alone) return { height, zooms };
  for (const page of pages) {
    const zoom = pageZoom(page, height);
    if (zoom < 1) zooms[page.key] = zoom;
  }
  return { height, zooms };
}

/** "1 photo", "3 photos". */
export const photoCountText = (count) => plural(count, 'photo');

/**
 * What a screen reader hears for a stamp: its name, date, UNESCO and how many photos, or
 * for a landmark ticked "been here" with no photo (23 Nov 2026), that it was ticked.
 */
export function stampDescription(stamp) {
  return [
    stamp.name,
    stamp.stampedOn ? `stamped ${formatDay(stamp.stampedOn)}` : 'stamped',
    stamp.isUnesco ? 'UNESCO World Heritage Site' : null,
    stamp.ticked && !stamp.photo ? 'ticked as been here, no photo yet' : photoCountText(stamp.photoCount),
  ]
    .filter(Boolean)
    .join(', ');
}
