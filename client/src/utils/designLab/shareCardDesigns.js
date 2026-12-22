// Dev server only (22 Dec 2026, the user's wish: the medal, share and social images "are terrible",
// so try new ones): four new looks for the share cards, each drawn for the medal card, the map card
// and the year's cover, as a post or a story. Drawn with the share card's own parts (the map, the
// medal, the fonts) so a look the user picks can be moved into drawShareCard. No tests: the design lab's rule.
import { cardLayout, cardCanvas, cardMap, drawMap, fittedText, fittedLabel, loadFonts, canvasPng, paintWatercolour, CARD_MAP_LOOK, cardMapBox, roundedRectPath, namesOf, mapTransform, drawCountryMap, font, textLines, MAP_TOP, MAP_WIDTH, MAP_BOTTOM_NO_ANTARCTICA, loadCardPhoto } from '@/utils/shareCard/drawShareCard';
import { badgeCardOptions, bucketCardOptions, challengeCardOptions, goalCardOptions, oneShotCardOptions, vsCardOptions } from '@/utils/shareCard/cardOptions';
import { ONE_SHOTS } from '@/utils/oneShots/oneShotItems';
import * as ONE_SHOT_PHOTO_DATA from '@/utils/oneShots/oneShotPhotos';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { loadMedalPicture, medalAspect } from '@/utils/achievements/medalArt';
import { WORLD_VIEW, placeBox } from '@/utils/shareCard/cardMapView';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { projectToMap } from '@/utils/map/projection';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';

// The sample trip, by its saved name (Trip.title, up to 120 letters), and the same trip with a long one
const TRIP_SAMPLE = {
  kicker: 'Charlie & Alex’s trip',
  title: 'Easter in Europe',
  tagline: '12 – 20 April 2025',
  started: 'Apr 2025',
  days: 9,
  highlight: ['FR', 'IT'],
  stops: [
    { code: 'FR', name: 'France', date: '12 APR', day: 1, nights: 5, isNew: false },
    { code: 'IT', name: 'Italy', date: '17 APR', day: 6, nights: 3, isNew: true },
  ],
  stats: [{ value: 9, label: 'Days' }, { value: 2, label: 'Countries' }, { value: 4, label: 'Photos' }],
};

// A year of three trips, for the year cover's new layouts: each trip with its month (0 is January),
// and each country with the month it was first reached that year
const YEAR_TRIPS_SAMPLE = {
  kicker: 'Charlie & Alex’s travels',
  title: '2025',
  tagline: 'My year in travel',
  highlight: ['FR', 'IT', 'PT', 'MA'],
  trips: [
    { title: 'Easter in Europe', month: 3, dates: '12 – 20 Apr', places: ['France', 'Italy'] },
    { title: 'Long weekend in Lisbon', month: 6, dates: '10 – 14 Jul', places: ['Portugal'] },
    { title: 'Christmas in Marrakech', month: 11, dates: '23 – 29 Dec', places: ['Morocco'] },
  ],
  countries: [
    { code: 'FR', name: 'France', month: 3 },
    { code: 'IT', name: 'Italy', month: 3, isNew: true },
    { code: 'PT', name: 'Portugal', month: 6 },
    { code: 'MA', name: 'Morocco', month: 11, isNew: true },
  ],
  stats: [{ value: 4, label: 'Countries' }, { value: 2, label: 'New countries' }, { value: 86, label: 'Photos' }],
};

export const SAMPLE_CARDS = Object.freeze({
  trip: TRIP_SAMPLE,
  yearTrips: YEAR_TRIPS_SAMPLE,
  tripLong: { ...TRIP_SAMPLE, title: 'Charlie’s 40th birthday trip: a slow spring wander through Provence, the Riviera and the Amalfi Coast' },
  medal: { kicker: 'Silver medal', title: 'Malta', medal: 'silver', earned: '22 Dec 2026', person: 'Charlie', stats: [{ value: 2, label: 'Landmarks stamped' }, { value: 3, label: 'Landmarks in Malta' }] },
  map: {
    kicker: 'My travel map',
    title: 'Charlie & Alex’s travels',
    highlight: ['FR', 'IT', 'ES', 'GB', 'US', 'MX', 'IN', 'MA', 'ZA', 'NZ', 'TR', 'GR', 'PT', 'TZ', 'MY'],
    stats: [{ value: 15, label: 'Countries' }, { value: 5, label: 'Continents' }, { value: 25, label: 'Landmarks' }],
  },
  year: {
    kicker: 'Charlie & Alex’s travels',
    title: '2025',
    tagline: 'My year in travel',
    highlight: ['FR', 'IT'],
    stats: [{ value: 2, label: 'Countries' }, { value: 1, label: 'New country' }, { value: 4, label: 'Photos' }],
  },
});

// The other share cards the site makes (22 Dec 2026, the user's wish: each on the page as the site
// draws it today and in the ticket look), in the page's order; `short` is its button at the top
export const EXTRA_KINDS = Object.freeze([
  { id: 'bucket', name: 'Bucket list ticked off', short: 'Bucket list' },
  { id: 'oneShot', name: 'Life’s One Shots ticked', short: 'One Shots' },
  { id: 'badge', name: 'Badge earned', short: 'Badge' },
  { id: 'challenge', name: 'Friends challenge result', short: 'Challenge' },
  { id: 'vs', name: 'Vs mode medals', short: 'Vs mode' },
  { id: 'goal', name: 'Goal reached', short: 'Goal' },
]);

// The site's red and tan badge sticker is gone from the badge cards (the user's wish, 22 Dec 2026):
// the badge is drawn only as the little country badges
const NOT_BADGE = EXTRA_KINDS.map((kind) => kind.id).filter((id) => id !== 'badge');

export const DESIGNS = Object.freeze([
  { id: 'ticketNavy', name: 'Site ticket: navy', note: 'The site’s navy ticket: side punches, dashed gold line inside a fine gold edge, barcode, a stub for the numbers.', group: 'ticket', kinds: ['map'] },
  { id: 'ticketCream', name: 'Site ticket: cream', note: 'The same ticket in cream with navy words, laid on navy leather.', group: 'ticket', kinds: ['map'] },
  { id: 'ticketWindowMap', name: 'Map ticket: admit one', note: 'The admit one ticket with the world in gold outline across its face, with the medal straight on the navy. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketCreamMap', name: 'Map ticket: cream', note: 'The cream site ticket with the world in navy outline across its face. Medal card only.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketNavyMap', name: 'Map ticket: navy', note: 'The navy site ticket with the world in gold outline across its face, under the medal and words. Medal card only: the map and year cards already have a map.', group: 'ticket', kinds: ['medal'] },
  { id: 'ticketWindow', name: 'Site ticket: admit one', note: 'Navy ticket with an ADMIT ONE band, the picture straight on the navy.', group: 'ticket', kinds: ['map'] },
  { id: 'tripRouteNavy', name: 'Trip route: navy', note: 'A close-up map of the trip’s places with a dotted route, the stops listed like boarding-pass legs with their dates and nights, and a strip of the trip’s days with the arrival days stamped.', section: 'tripJourney', kinds: ['trip', 'tripLong'] },
  { id: 'tripRouteCream', name: 'Trip route: cream', note: 'The same trip layout as a cream ticket with navy words, laid on navy leather, the map in navy and gold.', section: 'tripJourney', kinds: ['trip', 'tripLong'] },
  { id: 'tripRouteBurgundy', name: 'Trip route: burgundy', note: 'The same trip layout as a burgundy ticket on navy, the map in cream.', section: 'tripJourney', kinds: ['trip', 'tripLong'] },
  { id: 'ticketNavyOpen', name: 'Site ticket: navy', note: 'The navy ticket with the bigger map: no box, the world across the ticket’s width on the ticket’s own navy, cream land with navy borders, the places in gold and burgundy, a gold pin on the small ones.', section: 'mapOpen', kinds: ['map'] },
  { id: 'ticketCreamOpen', name: 'Site ticket: cream', note: 'The cream ticket with the bigger map: white land outlined in navy on the cream, the places in gold and burgundy, gold pins on the small ones.', section: 'mapOpen', kinds: ['map'] },
  { id: 'ticketWindowOpen', name: 'Site ticket: admit one', note: 'The admit one ticket with the bigger map on the navy.', section: 'mapOpen', kinds: ['map'] },
  ...YEAR_LAYOUTS.flatMap((layout) =>
    YEAR_LOOKS.map((look) => ({ id: `${layout.id}${look.suffix}`, name: `${layout.name}: ${look.name}`, note: look.note ?? layout.note, section: 'yearLayouts', kinds: ['yearTrips'] })),
  ),
  { id: 'extraNavy', name: 'Site ticket: navy', note: 'The navy site ticket: the picture on the navy, the lines under it, the numbers on the stub. A photo is a white-edged print, slightly turned; a place is a close-up map on the Navy atlas sea.', section: 'extra', kinds: NOT_BADGE },
  { id: 'extraCream', name: 'Site ticket: cream', note: 'The same ticket in cream with navy words, laid on navy leather.', section: 'extra', kinds: NOT_BADGE },
  { id: 'extraWindow', name: 'Site ticket: admit one', note: 'The same navy ticket with an ADMIT ONE band, on burgundy.', section: 'extra', kinds: NOT_BADGE },
  ...[
    ['Navy', 'navy', 'The badge as little round badges, one for each country it counts, the country’s outline inside: navy with a gold rim, the tenth (the one that earned it) gold. Navy, cream and gold only.'],
    ['Cream', 'cream', 'The same little badges on the cream ticket, laid on navy leather.'],
    ['Window', 'admit one', 'The same little badges on the navy ticket with an ADMIT ONE band, on burgundy.'],
  ].map(([suffix, look, note]) => ({ id: `extra${suffix}Circles`, name: `Country badges: ${look}`, note, section: 'extra', kinds: ['badge'] })),
]);

// ---- The other share cards in the ticket look (22 Dec 2026, the user's wish). Their words are the
// site's own (cardOptions.js) from a sample: what the mock-ups add is the corner's words, a
// kicker without the date when the corner shows it, and the lines under the picture
const SAMPLE_DAY = '2026-12-22T10:00:00.000Z';
const SAMPLE_MAP = { stats: { countries: 15, continents: 5, landmarks: 25 }, visits: [], splitUk: false };
// Served by the dev server from assets/ (vite.config.js): a test photo, and a One Shot's Commons photo
const BUCKET_PHOTO = '/seed-photos/cinque-terre/display.webp';
const ONE_SHOT_KEY = 'african-elephant';

let extraSamples = null;
function extraSample() {
  if (!extraSamples) {
    const shot = ONE_SHOTS.find((item) => item.key === ONE_SHOT_KEY);
    const ticks = ONE_SHOTS.filter((item) => item.list === shot.list && item.key !== ONE_SHOT_KEY)
      .slice(0, 10)
      .map((item) => ({ itemKey: item.key }))
      .concat({ itemKey: ONE_SHOT_KEY });
    const credit = oneShotPhotoInfo(ONE_SHOT_PHOTO_DATA, ONE_SHOT_KEY);
    const original = {
      bucket: bucketCardOptions({ title: 'Walk the Cinque Terre', countryCode: 'IT', moment: { countryCode: 'IT', photos: [{ kind: 'PHOTO', displayUrl: BUCKET_PHOTO }] } }, { items: 24, done: 7 }),
      oneShot: oneShotCardOptions(shot, { countryCode: 'TZ', photos: [] }, { photo: { ...credit, webp: `/local-media/oneShotPhotos/${ONE_SHOT_KEY}-480.webp` }, ticks }),
      badge: badgeCardOptions({ key: 'countries-10', group: 'countries', earnedAt: SAMPLE_DAY }, SAMPLE_MAP),
      challenge: challengeCardOptions({ title: 'most landmarks this summer', measure: 'LANDMARKS', result: { medal: 'GOLD', rank: 1, memberCount: 6, count: 12 } }),
      vs: vsCardOptions({ title: 'The Smiths vs the Joneses', members: [{ isYou: true, gold: 3, silver: 2, bronze: 1, place: 1, counting: true }, { counting: true }, { counting: true }, { counting: true }] }),
      goal: goalCardOptions({ kind: 'REGION', region: 'scandinavia', progress: { have: 3, need: 3, done: ['DK', 'NO', 'SE'] }, achievedAt: SAMPLE_DAY }, SAMPLE_MAP),
    };
    const day = '22 DEC 2026';
    extraSamples = {
      original,
      ticket: {
        bucket: { ...original.bucket, corner: '7 OF 24', captions: [{ style: 'place', text: 'Italy' }] },
        oneShot: { ...original.oneShot, corner: 'SEEN IT', captions: [{ style: 'place', text: 'Tanzania' }, { style: 'credit', text: original.oneShot.photoCredit }] },
        badge: { ...original.badge, kicker: 'New badge', corner: day, captions: [{ style: 'note', text: original.badge.note }] },
        challenge: { ...original.challenge, corner: '1ST OF 6', captions: [{ style: 'awarded', text: 'Charlie' }, { style: 'note', text: original.challenge.note }] },
        vs: { ...original.vs, corner: '1ST OF 4', captions: [{ style: 'note', text: original.vs.note }] },
        goal: { ...original.goal, kicker: 'Goal reached', corner: day, captions: [{ style: 'place', text: namesOf(new Set(original.goal.highlight)).join(', ') }] },
      },
    };
  }
  return extraSamples;
}

/** One map style as a PNG blob: the sample map card's places, no card round it. */
export async function drawMapStyle(styleId) {
  const style = MAP_STYLES.find((m) => m.id === styleId);
  const width = 1000;
  const box = { x: 0, y: 0, width, height: (width / 1000) * 470 };
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = box.height;
  const ctx = canvas.getContext('2d');
  const palette = { ...CARD_MAP_LOOK.palette, land: style.land, landEdge: style.edge, ice: style.land, iceEdge: style.edge, brown: style.edge, visits: spread(style.visits) };
  drawMap(ctx, { box, highlight: new Set(SAMPLE_CARDS.map.highlight), splitUk: false, colours: {}, withAntarctica: false, view: null, detail: null, palette, seaPainter: style.sea, radius: 0, edgeWidth: 1.1, frameWidth: 0 });
  return canvasPng(canvas);
}

/** One design of one kind of card as a PNG blob. kind: 'medal' | 'map' | 'year' | 'trip' | 'yearTrips', or an EXTRA_KINDS id; format: 'post' | 'story'. */
export async function drawDesignCard({ design, kind, format = 'post' }) {
  const extra = EXTRA_KINDS.some((entry) => entry.id === kind);
  const card = extra ? extraSample().ticket[kind] : SAMPLE_CARDS[kind];
  const layout = cardLayout(format);
  const [, medalPicture, photo, landmarks] = await Promise.all([
    loadFonts().then(() => document.fonts?.load?.('700 80px Gelasio')),
    card.medal ? loadMedalPicture(card.medal) : null,
    extra && card.photo ? loadCardPhoto(card.photo) : null,
    kind === 'challenge' ? loadLandmarkPictures(CHALLENGE_LANDMARKS) : null,
  ]);
  const { canvas, ctx } = cardCanvas(layout);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  const fit = design.startsWith('tripRoute') || (extra && card.highlight?.length) ? await cardMap(new Set(card.highlight), 'fit') : null;
  DRAW[design](ctx, layout, kind, card, { medalPicture, shown: WORLD_VIEW, fit, photo, landmarks });
  return canvasPng(canvas);
}

// Kept so a picked design can reuse these without another import
export { cardMap, cardMapBox, namesOf, paintWatercolour };
