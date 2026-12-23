// The site's other pictures (24 Dec 2026, the user's wish: "find all of those and create a new dev
// page with them on"): every picture the site draws for people to keep or post that isn't a share
// card (those are /dev/share-cards'), each as the site draws it today, from a sample, for the
// picture lab (/dev/pictures). Dev server only; the design lab's rule: no tests.
// Left out: the shop's previews (a person's own photo on a product's photo) and the photo copies
// (their photos, made smaller).
import { canvasPng, cardCanvas } from '@/utils/shareCard/drawShareCard';
import { drawMapPoster, POSTER_LOOKS } from '@/utils/poster/drawMapPoster';
import { posterSubtitle } from '@/utils/poster/posterOptions';
import { drawPostcard, loadImage } from '@/utils/postcards/drawPostcard';
import { placePoster, postcardArt } from '@/utils/postcards/postcardArt';
import { POSTCARD_STYLES } from '@/utils/postcards/postcardRules';
import { drawRecapStory, STORY_NAMES } from '@/utils/recap/recapStories';
import { revealPainter } from '@/utils/travelVideos/drawReveal';
import { slideshowPainter } from '@/utils/travelVideos/drawSlideshow';
import { passportPainter } from '@/utils/travelVideos/drawPassport';
import { passportPlan, revealPlaces, revealTimeline, slideshowPlan } from '@/utils/travelVideos/videoRules';
import { VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { drawCompareMap } from '@/utils/compare/drawCompareMap';
import {
  TICKET_LOOK_NAMES,
  drawTicketCompare,
  drawTicketDesktopWallpaper,
  drawTicketPassport,
  drawTicketPhoneWallpaper,
  drawTicketPostcardBack,
  drawTicketPostcardFront,
  drawTicketReveal,
  drawTicketSlideshow,
  drawTicketStory,
} from '@/utils/designLab/pictureTicketDesigns';

// ---- The samples: Charlie and Alex's map, as the share card lab has them
const MAP_NAME = 'Charlie & Alex’s travels';
const PLACES = ['FR', 'IT', 'ES', 'PT', 'GR', 'DE', 'GB', 'IE', 'NL', 'US', 'MX', 'JP', 'TH', 'IN', 'MA', 'ZA', 'AU', 'NZ', 'CU', 'JO'];
const STATS = { countries: PLACES.length, continents: 5, countriesInWorld: 228 };
const VISITS = PLACES.map((countryCode, i) => ({ countryCode, status: i === 6 ? 'LIVED' : 'VISITED', firstVisitedOn: `${2004 + i}-0${(i % 9) + 1}-12` }));
const MAP = { id: 'lab-map', name: MAP_NAME, splitUk: false, visits: VISITS, stats: STATS, strings: [] };

// Served by the dev server from assets/ (vite.config.js)
const SEED_PHOTO = (slug) => `/seed-photos/${slug}/display.webp`;
const PHOTOS = [
  ['eiffel-tower', 'FR', '2019-04-12T10:00:00Z'],
  ['colosseum', 'IT', '2019-04-16T10:00:00Z'],
  ['sagrada-familia', 'ES', '2020-06-02T10:00:00Z'],
  ['tower-bridge', 'GB', '2021-09-20T10:00:00Z'],
  ['golden-gate-bridge', 'US', '2022-05-08T10:00:00Z'],
  ['cinque-terre', 'IT', '2023-07-03T10:00:00Z'],
].map(([slug, countryCode, takenAt]) => ({ id: slug, countryCode, takenAt, kind: 'PHOTO', displayUrl: SEED_PHOTO(slug) }));

const RECAP = {
  year: 2025,
  places: ['FR', 'IT', 'GR', 'PT', 'MA'],
  countries: 5,
  specialPlaces: 0,
  continents: 2,
  newCountries: ['GR', 'MA'],
  photos: 214,
  videos: 6,
  topCountries: [
    { countryCode: 'IT', photos: 96 },
    { countryCode: 'GR', photos: 58 },
    { countryCode: 'FR', photos: 34 },
  ],
  highlights: [],
  stamps: {
    count: 7,
    landmarks: [
      { id: 'l1', name: 'Colosseum', countryCode: 'IT' },
      { id: 'l2', name: 'Acropolis of Athens', countryCode: 'GR' },
      { id: 'l3', name: 'Eiffel Tower', countryCode: 'FR' },
      { id: 'l4', name: 'Belém Tower', countryCode: 'PT' },
    ],
  },
  trips: [
    { id: 't1', title: 'Paris in the spring', startDate: '2025-04-12', endDate: '2025-04-16', countryCodes: ['FR'] },
    { id: 't2', title: 'Italian summer', startDate: '2025-07-02', endDate: '2025-07-16', countryCodes: ['IT'] },
    { id: 't3', title: 'Island hopping in Greece', startDate: '2025-09-04', endDate: '2025-09-18', countryCodes: ['GR'] },
    { id: 't4', title: 'Marrakech for New Year', startDate: '2025-12-28', endDate: '2026-01-03', countryCodes: ['MA'] },
  ],
  moments: 9,
  firstReached: [],
};

const stamp = (landmarkId, name, extra = {}) => ({ landmarkId, name, stampedOn: '2023-09-22', isUnesco: false, ticked: false, photo: null, ...extra });
const PASSPORT = {
  map: { name: MAP_NAME, plan: { id: 'REGULAR', name: 'Business' }, passportColour: null, passportLettering: null },
  totals: { countries: 3, landmarks: 9, unesco: 2 },
  pages: [
    { countryCode: 'JO', status: 'VISITED', enteredOn: '2023-09-22', stamps: [stamp('petra', 'Petra', { isUnesco: true })] },
    { countryCode: 'IT', status: 'VISITED', enteredOn: '2019-04-16', stamps: [stamp('colosseum', 'Colosseum', { isUnesco: true }), stamp('pisa', 'Leaning Tower of Pisa'), stamp('rialto', 'Rialto Bridge')] },
    {
      countryCode: 'GB',
      status: 'LIVED',
      enteredOn: '1990-01-14',
      stamps: [stamp('a', 'Big Ben'), stamp('b', 'Stonehenge', { ticked: true }), stamp('c', 'Bath'), stamp('d', 'Durham'), stamp('e', 'York')],
    },
  ],
};

const POSTCARD = {
  kind: 'PHOTO',
  countryCode: 'FR',
  landmark: null,
  pictureUrl: SEED_PHOTO('eiffel-tower'),
  message: 'Made it to Paris! The tower sparkles every hour after dark and we’ve eaten far too many croissants. Wish you were here. Love to everyone.',
  toName: 'Grandma Rose',
  fromName: 'Charlie & Alex',
  sentAt: '2025-04-14T10:00:00.000Z',
};

// ---- Drawing each
const posterPng = async (options) => canvasPng(await drawMapPoster({ title: MAP_NAME, subtitle: posterSubtitle(STATS), highlight: PLACES, ...options }));

async function postcardSide(card, side) {
  const drawn = await drawPostcard(card, postcardArt(card));
  return canvasPng(drawn[side]);
}

// The videos: one frame at a time, at `at` of the way through, or (a slideshow) halfway through
// its first slide of a kind
const videoFrame = async (scene, at) => {
  const { painter, seconds, plan } = await scene();
  const { canvas, ctx } = cardCanvas(VIDEO_LAYOUT);
  const slide = typeof at === 'string' ? plan.slides.find((entry) => entry.kind === at) : null;
  painter.draw(ctx, slide ? slide.at + slide.seconds / 2 : seconds * at);
  return canvasPng(canvas);
};
let revealScene = null;
const reveal = () =>
  (revealScene ??= (async () => {
    const timeline = revealTimeline(revealPlaces(MAP.visits, { splitUk: false }), {});
    return { painter: await revealPainter({ map: MAP, timeline, strings: [], continents: STATS.continents }), seconds: timeline.seconds };
  })());
let slideshowScene = null;
const slideshow = () =>
  (slideshowScene ??= (async () => {
    const plan = slideshowPlan(PHOTOS);
    const pictures = new Map(await Promise.all(plan.photos.map(async (photo) => [photo.id, await loadImage(photo.displayUrl)])));
    const codes = [...new Set(plan.photos.map((photo) => photo.countryCode))];
    const posters = new Map(await Promise.all(codes.map(async (code) => [code, await loadImage(placePoster(code)?.url)])));
    return { painter: await slideshowPainter({ map: MAP, plan, pictures, posters }), seconds: plan.seconds, plan };
  })());
let passportScene = null;
const passport = () =>
  (passportScene ??= (async () => {
    const plan = passportPlan(PASSPORT);
    return { painter: await passportPainter({ passport: PASSPORT, plan }), seconds: plan.seconds };
  })());

// The new ticket designs (pictureTicketDesigns.js), one in each ticket: "Name · Ticket · Navy"
const tickets = (id, name, ratio, draw, note = 'New: the share cards’ ticket.') =>
  TICKET_LOOK_NAMES.map(({ look, name: lookName }) => ({ id: `${id}-ticket-${look}`, name: `${name} · Ticket · ${lookName}`, note, ratio, draw: () => draw(look) }));
const COMPARE = { both: ['FR', 'IT', 'ES', 'GB'], onlyA: ['US', 'MX', 'CU'], onlyB: ['JP', 'TH', 'AU', 'NZ'] };

const FRAMES = [
  ['start', 0.08, 'Near the start'],
  ['middle', 0.5, 'Halfway'],
  ['end', 0.98, 'The end'],
];

// ---- The page's sections: each picture's name, what it is, its shape (CSS aspect ratio) and how
// it's drawn (-> a PNG blob)
export const PICTURE_SECTIONS = Object.freeze([
  {
    id: 'poster',
    name: 'Map poster',
    note: 'Statistics → Map Poster. A print-size PNG at 300 dpi (A4 to 70 × 50 cm, or your own size), in any of the map styles or Old paper. Drawn here small.',
    items: POSTER_LOOKS.map((look) => ({
      id: `poster-${look.id}`,
      name: `Poster · ${look.label}`,
      note: look.id === 'paper' ? 'The sepia old paper look.' : `In the ${look.label} style.`,
      ratio: '297/210',
      draw: () => posterPng({ width: 1414, height: 1000, look: look.id }),
    })).concat({
      id: 'poster-no-names',
      name: 'Poster · no place names',
      note: 'With “Show the places’ names” off.',
      ratio: '297/210',
      draw: () => posterPng({ width: 1414, height: 1000, look: 'animated', showNames: false }),
    }),
  },
  {
    id: 'wallpaper',
    name: 'Wallpapers',
    note: 'The Map Poster’s other sizes: a phone’s wallpaper (1,290 × 2,796) and a computer’s (3,840 × 2,160). Drawn here at half size.',
    items: [
      { id: 'wallpaper-phone', name: 'Phone wallpaper', note: 'Its words kept clear of the lock screen’s clock and buttons.', ratio: '1290/2796', draw: () => posterPng({ width: 645, height: 1398, look: 'animated', wallpaper: 'phone' }) },
      { id: 'wallpaper-phone-starry', name: 'Phone wallpaper · Starry night', note: 'The same in a pictured sea.', ratio: '1290/2796', draw: () => posterPng({ width: 645, height: 1398, look: 'starry', wallpaper: 'phone' }) },
      { id: 'wallpaper-desktop', name: 'Computer wallpaper', note: 'The poster at a screen’s shape.', ratio: '16/9', draw: () => posterPng({ width: 1920, height: 1080, look: 'animated', wallpaper: 'desktop' }) },
      ...tickets('wallpaper-phone', 'Phone wallpaper', '1290/2796', (look) => drawTicketPhoneWallpaper(look, MAP), 'New: the ticket under the lock screen’s clock, clear of its buttons.'),
      ...tickets('wallpaper-desktop', 'Computer wallpaper', '16/9', (look) => drawTicketDesktopWallpaper(look, MAP), 'New: a landscape ticket, the numbers on its stub.'),
    ],
  },
  {
    id: 'postcards',
    name: 'Postcards',
    note: 'A place’s ticket → Send a postcard. 1,200 × 800, front and back, in four styles; the front a photo (yours, a landmark’s, a city’s or the wilderness) or the place’s travel poster.',
    items: [
      ...POSTCARD_STYLES.flatMap((style) =>
        ['front', 'back'].map((side) => ({
          id: `postcard-${style}-${side}`,
          name: `Postcard · ${style[0].toUpperCase()}${style.slice(1)} · ${side}`,
          note: side === 'front' ? 'Your own photo of Paris on the front.' : 'The message, the stamp, the postmark and who it’s to.',
          ratio: '3/2',
          draw: () => postcardSide({ ...POSTCARD, style }, side),
        })),
      ),
      { id: 'postcard-serif', name: 'Postcard · Classic · serif lettering', note: 'The front’s other lettering.', ratio: '3/2', draw: () => postcardSide({ ...POSTCARD, style: 'classic', frontFont: 'serif' }, 'front') },
      { id: 'postcard-comic', name: 'Postcard · Classic · comic lettering', note: 'The front’s other lettering.', ratio: '3/2', draw: () => postcardSide({ ...POSTCARD, style: 'classic', frontFont: 'comic' }, 'front') },
      {
        id: 'postcard-poster',
        name: 'Postcard · Vintage · a country’s poster',
        note: 'A country card with its travel poster on the front.',
        ratio: '3/2',
        draw: () => postcardSide({ ...POSTCARD, kind: 'COUNTRY', countryCode: 'JP', pictureUrl: null, style: 'vintage' }, 'front'),
      },
      ...tickets('postcard-front', 'Postcard · front', '3/2', (look) => drawTicketPostcardFront(look, POSTCARD), 'New: the photo as a print on the ticket, “Greetings from” and the country on its stub.'),
      ...tickets('postcard-back', 'Postcard · back', '3/2', (look) => drawTicketPostcardBack(look, POSTCARD), 'New: the ticket torn down the middle, the message on the left, the stamp, postmark and “To” on the right.'),
    ],
  },
  {
    id: 'stories',
    name: 'Year in travel stories',
    note: 'Year of Travel → the last slide → Make my stories. A 1,080 × 1,920 story for each slide, in the old share card’s cream look. The last is the year’s card as a story.',
    items: Object.entries(STORY_NAMES).map(([kind, words]) => ({
      id: `story-${kind}`,
      name: `Story · ${words[0].toUpperCase()}${words.slice(1)}`,
      note: kind === 'share' ? 'Still the old cream card: the share window now offers the ticket designs instead.' : '',
      ratio: '9/16',
      draw: () => drawRecapStory(kind, { recap: RECAP, map: MAP }),
    })).concat(
      Object.entries(STORY_NAMES).flatMap(([kind, words]) =>
        tickets(`story-${kind}`, `Story · ${words[0].toUpperCase()}${words.slice(1)}`, '9/16', (look) => drawTicketStory(kind, look, { recap: RECAP, map: MAP, photos: PHOTOS }), kind === 'share' ? 'New: the year’s card in its “Months” design, one of those the share window offers.' : 'New: the year cover’s ticket.'),
      ),
    ),
  },
  {
    id: 'videos',
    name: 'Travel videos',
    note: 'Statistics → Travel videos. 1,080 × 1,920 videos; shown here as single frames.',
    items: [
      ...FRAMES.map(([id, at, words]) => ({ id: `reveal-${id}`, name: `Map reveal · ${words}`, note: 'Your countries filling in on the map, in the order first visited.', ratio: '9/16', draw: () => videoFrame(reveal, at) })),
      ...[
        ['intro', 'Its start'],
        ['title', 'A place’s title'],
        ['photo', 'A photo'],
        ['end', 'The end'],
      ].map(([kind, words]) => ({ id: `slideshow-${kind}`, name: `Photo slideshow · ${words}`, note: 'Your photos, panned and zoomed, each place brought in by its poster.', ratio: '9/16', draw: () => videoFrame(slideshow, kind) })),
      ...FRAMES.map(([id, at, words]) => ({ id: `passport-${id}`, name: `Passport · ${words}`, note: 'Your passport’s pages turning, stamped.', ratio: '9/16', draw: () => videoFrame(passport, at) })),
      ...FRAMES.flatMap(([id, at, words]) => tickets(`reveal-${id}`, `Map reveal · ${words}`, '9/16', (look) => drawTicketReveal(look, at, MAP), 'New: the countries so far on the ticket, the latest named.')),
      ...[
        ['intro', 'Its start'],
        ['title', 'A place’s title'],
        ['end', 'The end'],
      ].flatMap(([kind, words]) => tickets(`slideshow-${kind}`, `Photo slideshow · ${words}`, '9/16', (look) => drawTicketSlideshow(look, kind, { map: MAP, photos: PHOTOS }), 'New: the slides between the photos as tickets (the photos stay as they are).')),
      ...FRAMES.flatMap(([id, at, words]) => tickets(`passport-${id}`, `Passport · ${words}`, '9/16', (look) => drawTicketPassport(look, at, PASSPORT), 'New: each page as a ticket, its stamps on it.')),
    ],
  },
  {
    id: 'compare',
    name: 'Compare maps',
    note: 'Statistics → Compare map. Two maps’ places together, on the page only (no download).',
    items: [
      {
        id: 'compare-map',
        name: 'Compare map',
        note: 'Places both have been, places only one has.',
        ratio: '2/1',
        draw: () => drawCompareMap(COMPARE),
      },
      ...tickets('compare-map', 'Compare map', '2/1', (look) => drawTicketCompare(look, { ...COMPARE, nameA: 'Charlie', nameB: 'Alex' }), 'New: a landscape ticket, the key on its stub.'),
    ],
  },
]);
