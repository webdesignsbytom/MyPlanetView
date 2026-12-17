// The passport (docs/API.md, "Passport"; docs/FEATURE-PLAN.md, "The passport"): how its
// stamps look, and the order of its pages.
// Utils
import { countryName } from '@/utils/map/countries';
import { formatDay } from '@/utils/functions/dates';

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
]);
const PLAN_COVER_COLOUR = { FREE: 'BURGUNDY', REGULAR: 'NAVY', PREMIUM: 'BLACK' };

/** The colour a plan's cover comes in, when none is chosen ('BURGUNDY' for Economy). */
export const planCoverColour = (plan) => PLAN_COVER_COLOUR[plan?.id] || PLAN_COVER_COLOUR.FREE;

// Its lettering, the foil stamped on it (27 Nov 2026, the user's wish: "we need an option for
// silver or gold lettering"), the server's PASSPORT_LETTERINGS (a test compares them): the
// --foil-gold-* or --foil-silver-* tokens, which Black and white turns grey
export const COVER_LETTERINGS = Object.freeze([
  { id: 'GOLD', label: 'Gold', token: 'gold' },
  { id: 'SILVER', label: 'Silver', token: 'silver' },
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
 */
export function bookLeaves(passport, { perLeaf = 2 } = {}) {
  const travellers = passport.travellers ?? [];
  const groups = [];
  for (let i = 0; i < travellers.length; i += perLeaf) groups.push(travellers.slice(i, i + perLeaf));
  const travellerLeaves = groups.length
    ? groups.map((group) => ({ key: `travellers-${group[0].id}`, kind: 'travellers', label: group.map((t) => t.name).join(' and '), travellers: group }))
    : [{ key: 'travellers', kind: 'travellers', label: 'Travellers', travellers: [] }];
  return [
    { key: 'cover', kind: 'cover', label: 'Cover' },
    ...travellerLeaves,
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
  const most = Math.max(BOOK_MIN_PX, Math.min(BOOK_MAX_PX, fits));
  const firstView = (room - top) * BOOK_TALLER;
  const usual = Math.max(BOOK_MIN_PX, Math.min(most, firstView));
  return Math.round(Math.max(usual, Math.min(need, fits)));
}

/** "1 photo", "3 photos". */
export const photoCountText = (count) => `${count} photo${count === 1 ? '' : 's'}`;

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
