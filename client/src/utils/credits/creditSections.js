// The credits page (18 Dec 2026, the user's wish: "build the credits page with all the credits",
// every credit staying where it's shown too): each photo the site shows, where it shows, who took
// it, its licence and where it's from. Pure: the generated credit lists come in as data
// (loadCredits.js fetches them).
// Utils
import { landmarkPhotoInfo } from '@/utils/map/landmarkPhotoInfo';
import { oneShotPhotoInfo } from '@/utils/oneShots/oneShotPhotoInfo';
import { festivalGuidePhoto } from '@/utils/countries/guidePhotos';
import { COUNTRIES, countryName } from '@/utils/map/countries';
import { countryPagePath } from '@/utils/countries/countryPages';
import { HOME_PAGE_PHOTOS, HOME_PLACES } from '@/utils/home/destinations';
import {
  ABOUT_BAND_PHOTOS,
  ABOUT_HERO_PHOTOS,
  PLANS_PHOTO,
  TRAVELLER_PHOTOS,
  aboutBandPictures,
  aboutHeroPictures,
  plansPicture,
  travellerPicture,
} from '@/utils/about/aboutPictures';
import {
  CHALLENGES_BAND_PHOTOS,
  CHALLENGES_HERO_SLUGS,
  CHALLENGES_OWN_PHOTOS,
  challengesBandPictures,
  challengesHeroPictures,
} from '@/utils/challenges/challengePictures';
import { HERO_PHOTOS, heroPictures } from '@/utils/bucketList/bucketHero';
import { PRICING_PHOTO_PLACES, PRICING_PHOTO_SLUGS, pricingPicture } from '@/utils/pricing/pricingPictures';
import { VS_GROUP_HERO_PHOTOS, VS_HERO_PHOTOS, vsGroupHeroPictures, vsHeroPictures } from '@/utils/vs/vsHeroPictures';
import { PASSPORT_HERO_SLUGS, passportHeroPictures } from '@/utils/passport/passportHero';
import { DAILY_HERO_SLUGS, dailyHeroPictures } from '@/utils/daily/dailyHeroPictures';
import { COUNTRIES_HERO_SLUGS, COUNTRIES_OWN_PHOTOS, countriesHeroPictures } from '@/utils/countries/countriesPictures';
import { ONE_SHOTS, ONE_SHOT_LISTS } from '@/utils/oneShots/oneShotItems';
import { ONE_SHOT_LIST_LABELS, ONE_SHOTS_NAME } from '@/utils/oneShots/oneShotWords';
import { pluralWord } from '@/utils/functions/plural';

// The licences' own pages where a credit names one without (the About page's photos)
const LICENCE_PAGES = {
  CC0: 'https://creativecommons.org/publicdomain/zero/1.0/',
  'Pixabay Content License': 'https://pixabay.com/service/license-summary/',
  'Pexels License': 'https://www.pexels.com/license/',
  'Unsplash License': 'https://unsplash.com/license',
};

// Said of a photo the site shows cut to another shape (Creative Commons 4.0 asks for it)
export const CROPPED_WORDS = 'Cropped.';
export const POSTCARD_WORDS = 'Also on postcard fronts, cropped.';

// Each section's id, title and where its photos show. `byCountry`: its photos are grouped by
// country, and each country has a page of its own (/credits/landmarks/japan), the section's page
// a card for each (1 Jan 2027, the user's wish: the landmarks alone are more than a thousand)
export const CREDIT_SECTIONS = Object.freeze([
  { id: 'home', title: 'The home page', where: 'The globe, and the photos its cards open.' },
  {
    id: 'pages',
    title: 'The other pages',
    where: 'The photos at the top, on the cards and in the banners of the About, FAQ, Pricing, bucket list, challenges, Vs mode, passport, daily landmark and country guides pages.',
  },
  {
    id: 'landmarks',
    title: 'Landmarks',
    byCountry: true,
    where:
      'On the map’s landmark cards, in the country guides, on the scrapbook page and in the daily landmark. Some are also on postcard fronts, cropped.',
  },
  { id: 'festivals', title: 'Festivals', where: 'In the country guides’ “When to go”.', byCountry: true },
  { id: 'one-shots', title: ONE_SHOTS_NAME, where: `In ${ONE_SHOTS_NAME} on the map, until a photo of your own takes its place.` },
]);

// A landmark's name made from its slug, for one the landmark list doesn't have (or when the list
// couldn't load): "angkor-wat" → "Angkor wat"
export const nameFromSlug = (slug) => {
  const words = String(slug).replace(/-/g, ' ').trim();
  return words ? words[0].toUpperCase() + words.slice(1) : '';
};

// A credit's `{ author, licence, licenceUrl, source }`, the licence's page filled in where one is known
const credit = ({ author, licence, licenceUrl, source }) => ({
  author: author || '',
  licence: licence || '',
  licenceUrl: licenceUrl || LICENCE_PAGES[licence] || '',
  source: source || '',
});

// A picture as a row draws it: `{ avif, webp, src }`, each source a srcset (one address is one too),
// with its own `width` and `height` when known (the full-screen view draws a small one at most
// twice its size: CreditPhotoViewer), and `full`, a bigger copy for full screen when the row shows
// a smaller one (the home page's cards)
const pictureOf = (info) =>
  info
    ? {
        avif: info.avif || '',
        webp: info.webp || '',
        src: info.src || info.webp || '',
        ...(info.width && info.height ? { width: info.width, height: info.height } : {}),
      }
    : null;

// `place`: where it shows, when its group's title doesn't say (the home page's, the pages')
// `word`: what the credit calls it ("Photo: …", the globe's "Picture: …")
const entry = (id, name, place, from, { picture = null, note = null, link = null, word = 'Photo' } = {}) => ({
  id,
  name,
  place,
  word,
  ...credit(from),
  picture,
  note,
  link,
});

// The user's own pictures (`ours`: the Mongol Rally photos, the banners' maps) are never listed
// (25 Dec 2026, the user's wish: "why are my own images in the credits page? we dont need that")

const byName = (a, b) => a.name.localeCompare(b.name, 'en');

// Lower case without accents, so "eiffel" finds "Eiffel" and "chichen" "Chichén"
const plain = (text) =>
  String(text || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase();

/** A country's part of its credits page's address, from its name: "Côte d’Ivoire" → "cote-d-ivoire". */
export const placeKey = (name) =>
  plain(name)
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');

// The group of landmarks with no country
export const OTHER_PLACE = Object.freeze({ key: 'other', title: 'Other landmarks' });

let countriesByKey = null;

/** The place an address's key names ("japan" → "Japan", "other" → "Other landmarks"), so its page is titled before the credits load; '' for none. */
export function placeTitle(key) {
  if (key === OTHER_PLACE.key) return OTHER_PLACE.title;
  countriesByKey ??= new Map(COUNTRIES.map((country) => [placeKey(country.name), country.name]));
  return countriesByKey.get(key) ?? '';
}

// Entries grouped by country, the countries A to Z, each group's entries A to Z, each group with
// its `key` in its page's address
function byCountry(entries, prefix) {
  const groups = new Map();
  for (const item of entries) {
    const key = item.code || '';
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(item.entry);
  }
  return [...groups]
    .map(([code, list]) => ({
      id: `${prefix}-${code ? code.toLowerCase() : OTHER_PLACE.key}`,
      key: code ? placeKey(countryName(code)) : OTHER_PLACE.key,
      title: code ? countryName(code) : OTHER_PLACE.title,
      entries: list.sort(byName),
    }))
    .sort((a, b) => (a.id.endsWith('-other') ? 1 : b.id.endsWith('-other') ? -1 : a.title.localeCompare(b.title, 'en')));
}

// The travel photos on the home page: its top's three (components/home/HomeHero.jsx; the turning
// globe's twenty cards and its picture of the Earth until 24 Dec 2026) and the row of four further
// down (components/home/HomeTravelRow.jsx)
function homeSection() {
  const places = HOME_PAGE_PHOTOS.map((id) => HOME_PLACES.find((place) => place.id === id)).map((place) =>
    entry(`home:${place.id}`, `${place.site}, ${place.country}`, 'The home page', place.credit, {
      picture: { avif: '', webp: '', src: place.image, full: place.image },
    }),
  );
  return [{ id: 'home-page', title: null, entries: places }];
}

function pagesSection({ photos, nameOf }) {
  // A page's photo cut from a landmark's (its credit is the landmark photo's)
  const fromLandmark = (slug, page, picture) => {
    const info = landmarkPhotoInfo(photos, slug);
    return info ? entry(`${page.id}:${slug}`, nameOf(slug), page.place, info, { picture: pictureOf(picture), note: CROPPED_WORDS }) : null;
  };
  const about = [
    // The hero's two, each with its own credit, both whole (3:2 already)
    ...ABOUT_HERO_PHOTOS.map((photo, at) =>
      entry(`about:${photo.key}`, photo.title, 'At the top of the page', photo, { picture: pictureOf(aboutHeroPictures()[at]) }),
    ),
    ...Object.entries(TRAVELLER_PHOTOS).map(([id, photo]) =>
      entry(`about:${id}`, photo.title, '“Who it is for”', photo, {
        picture: pictureOf(travellerPicture(id)),
        note: photo.noCropNote ? null : CROPPED_WORDS,
      }),
    ),
    entry('about:plans', PLANS_PHOTO.title, 'The banner to the plans', PLANS_PHOTO, { picture: pictureOf(plansPicture()), note: CROPPED_WORDS }),
    // The three under "How it works" (20 Dec 2026): Pexels', which doesn't ask to say a photo was cut
    ...ABOUT_BAND_PHOTOS.map((photo, at) =>
      entry(`about:${photo.key}`, photo.title, 'Under “How it works”', photo, { picture: pictureOf(aboutBandPictures()[at]) }),
    ),
  ];
  const pricing = Object.entries(PRICING_PHOTO_SLUGS).map(([place, slug]) =>
    fromLandmark(slug, { id: `pricing-${place.toLowerCase()}`, place: PRICING_PHOTO_PLACES[place] }, pricingPicture(place)),
  );
  // The user's Pixabay downloads (20 Dec 2026), each with its own credit
  const bucket = HERO_PHOTOS.map((photo, at) =>
    entry(`bucket:${photo.key}`, photo.title, 'At the top of the page', photo, {
      picture: pictureOf(heroPictures()[at]),
      note: photo.cropped ? CROPPED_WORDS : null,
    }),
  );
  // A landmark's photo credited as the landmark's; the balloons (20 Dec 2026, whole) and the zipline
  // with their own; the user's own rally photos left out
  const challenges = [
    ...CHALLENGES_HERO_SLUGS.map((slug, at) => {
      const page = { id: 'challenges', place: 'At the top of the challenges pages' };
      const own = CHALLENGES_OWN_PHOTOS[slug];
      if (own?.ours) return null;
      return own
        ? entry(`challenges:${slug}`, own.title, page.place, own, { picture: pictureOf(challengesHeroPictures()[at]) })
        : fromLandmark(slug, page, challengesHeroPictures()[at]);
    }),
    // The two above "How challenges work" (21 Dec 2026): the page's own, the marathon (CC0) and the
    // snowboarder (Pixabay's), with their own credits
    ...CHALLENGES_BAND_PHOTOS.map((photo, at) =>
      entry(`challenges-band:${photo.key}`, photo.title, 'Above “How challenges work”', photo, { picture: pictureOf(challengesBandPictures()[at]) }),
    ),
  ];
  const vs = [
    ...Object.entries(VS_HERO_PHOTOS).map(([key, photo], at) =>
      entry(`vs:${key}`, photo.title, 'At the top of the page', photo, { picture: pictureOf(vsHeroPictures()[at]) }),
    ),
    // A comparison's own page's four (21 Dec 2026)
    ...Object.entries(VS_GROUP_HERO_PHOTOS).map(([key, photo], at) =>
      entry(`vs-group:${key}`, photo.title, 'At the top of a comparison’s page', photo, { picture: pictureOf(vsGroupHeroPictures()[at]) }),
    ),
  ];
  const passport = PASSPORT_HERO_SLUGS.map((slug, at) => fromLandmark(slug, { id: 'passport', place: 'At the top of the passport page' }, passportHeroPictures()[at]));
  // The daily landmark's top (21 Dec 2026): six landmark prints, three either side
  const daily = DAILY_HERO_SLUGS.map((slug, at) => fromLandmark(slug, { id: 'daily', place: 'At the top of the page' }, dailyHeroPictures()[at]));
  const guides = [
    // A landmark's photo credited as the landmark's; Tokyo's (20 Dec 2026, whole) with its own
    ...COUNTRIES_HERO_SLUGS.map((slug, at) => {
      const page = { id: 'countries', place: 'At the top of the page' };
      const own = COUNTRIES_OWN_PHOTOS[slug];
      return own
        ? entry(`countries:${slug}`, own.title, page.place, own, { picture: pictureOf(countriesHeroPictures()[at]) })
        : fromLandmark(slug, page, countriesHeroPictures()[at]);
    }),
  ];
  return [
    { id: 'pages-about', title: 'About', entries: about.filter(Boolean) },
    { id: 'pages-pricing', title: 'Pricing', entries: pricing.filter(Boolean) },
    { id: 'pages-bucket', title: 'Bucket list', entries: bucket.filter(Boolean) },
    { id: 'pages-challenges', title: 'Challenges', entries: challenges.filter(Boolean) },
    { id: 'pages-vs', title: 'Vs mode', entries: vs },
    { id: 'pages-passport', title: 'Passport', entries: passport.filter(Boolean) },
    { id: 'pages-daily', title: 'Daily landmark', entries: daily.filter(Boolean) },
    { id: 'pages-countries', title: 'Country guides', entries: guides.filter(Boolean) },
  ].filter((group) => group.entries.length);
}

function landmarksSection({ photos, landmarkBySlug, postcards }) {
  const items = Object.keys(photos?.LANDMARK_PHOTOS || {}).map((slug) => {
    const landmark = landmarkBySlug.get(slug);
    const info = landmarkPhotoInfo(photos, slug);
    return {
      code: landmark?.countryCode || '',
      entry: entry(`landmark:${slug}`, landmark?.name || nameFromSlug(slug), '', info, {
        picture: pictureOf(info),
        note: postcards?.[slug] ? POSTCARD_WORDS : null,
      }),
    };
  });
  return byCountry(items, 'landmarks');
}

function festivalsSection(festivals) {
  const items = (festivals || []).map((festival) => {
    const info = festivalGuidePhoto(festival);
    const country = countryName(festival.code);
    return {
      code: festival.code,
      entry: entry(`festival:${festival.key}`, festival.name, '', info, {
        picture: pictureOf(info),
        link: { to: countryPagePath(festival.slug), label: `${country} guide` },
      }),
    };
  });
  return byCountry(items, 'festivals');
}

function oneShotsSection(oneShotPhotos) {
  return ONE_SHOT_LISTS.map((list) => ({
    id: `one-shots-${list.toLowerCase()}`,
    title: ONE_SHOT_LIST_LABELS[list],
    entries: ONE_SHOTS.filter((item) => item.list === list)
      .map((item) => {
        const info = oneShotPhotoInfo(oneShotPhotos, item.key);
        return info ? entry(`one-shot:${item.key}`, item.name, '', info, { picture: pictureOf(info) }) : null;
      })
      .filter(Boolean),
  })).filter((group) => group.entries.length);
}

/**
 * Every section of the credits page, in order, each `{ id, title, where, groups }`, a group
 * `{ id, title, entries }` and an entry `{ id, name, place, word, author, licence, licenceUrl,
 * source, picture, note, link }`. Its data: `landmarkPhotos` (utils/map/landmarkPhotos.js), `landmarks`
 * (the API's list, for their names and countries; null when it couldn't load, so the photos are
 * named from their slugs), `postcards` (utils/postcards/postcardPhotos.js POSTCARD_PHOTOS),
 * `festivals` (virtual:country-festival-photos) and `oneShotPhotos` (utils/oneShots/oneShotPhotos.js).
 */
export function creditSections({ landmarkPhotos = null, landmarks = null, postcards = null, festivals = [], oneShotPhotos = null } = {}) {
  const landmarkBySlug = new Map((landmarks || []).map((landmark) => [landmark.slug, landmark]));
  const nameOf = (slug) => landmarkBySlug.get(slug)?.name || nameFromSlug(slug);
  const groups = {
    home: homeSection(),
    pages: pagesSection({ photos: landmarkPhotos, nameOf }),
    landmarks: landmarksSection({ photos: landmarkPhotos, landmarkBySlug, postcards }),
    festivals: festivalsSection(festivals),
    'one-shots': oneShotsSection(oneShotPhotos),
  };
  return CREDIT_SECTIONS.map((section) => ({ ...section, groups: groups[section.id] })).filter((section) => section.groups.length);
}

/** Does this entry (in this group) match the search? Every word must be in its name, place, group, author or licence. */
export function matchesCredit(item, words, groupTitle = '') {
  if (!words.length) return true;
  const text = plain([item.name, item.place, groupTitle, item.author, item.licence].join(' '));
  return words.every((word) => text.includes(word));
}

/** The search's words, plain: empty when there's nothing to search for. */
export const searchWords = (query) => plain(query).split(/\s+/).filter(Boolean);

/** The sections with only the entries the search matches; a group or section with none left out. */
export function filterCredits(sections, query) {
  const words = searchWords(query);
  if (!words.length) return sections;
  return sections
    .map((section) => ({
      ...section,
      groups: section.groups
        .map((group) => ({ ...group, entries: group.entries.filter((item) => matchesCredit(item, words, group.title || '')) }))
        .filter((group) => group.entries.length),
    }))
    .filter((section) => section.groups.length);
}

/** An element id from a credit's id ("landmark:angkor-wat" → "credit-landmark-angkor-wat"). */
export const creditElementId = (id) => `credit-${String(id).replace(/[^a-z0-9-]+/gi, '-')}`;

/** How many photos the sections hold. */
export const creditCount = (sections) => sections.reduce((sum, section) => sum + section.groups.reduce((n, group) => n + group.entries.length, 0), 0);

// One of the entries with a photo to show, picked by `random` (0 to 1), or null
const pickCover = (entries, random) => {
  const shown = entries.filter((item) => item.picture?.src);
  return shown.length ? shown[Math.min(shown.length - 1, Math.floor(random() * shown.length))] : null;
};

/**
 * The sections with a `cover` on each, and on each of their groups: one of its photos, picked at
 * random (1 Jan 2027, the user's wish: "a card for each country with a random photo"), for the
 * cards that open their pages; null where none has a photo to show.
 */
export const withCovers = (sections, random = Math.random) =>
  sections.map((section) => ({
    ...section,
    cover: pickCover(
      section.groups.flatMap((group) => group.entries),
      random,
    ),
    groups: section.groups.map((group) => ({ ...group, cover: pickCover(group.entries, random) })),
  }));

// At most this many photos show for a search, so a word that matches most of them doesn't load them all
export const CREDITS_SEARCH_LIMIT = 60;

/** The sections cut to their first `max` photos, in order; a group or section left with none left out. */
export function limitCredits(sections, max = CREDITS_SEARCH_LIMIT) {
  let left = max;
  return sections
    .map((section) => ({
      ...section,
      groups: section.groups
        .map((group) => {
          const entries = group.entries.slice(0, Math.max(0, left));
          left -= entries.length;
          return { ...group, entries };
        })
        .filter((group) => group.entries.length),
    }))
    .filter((section) => section.groups.length);
}

/** What the search shows, said: "All 1,753 photos", "3 of 1,753 photos", "No photo matches “x”". */
export function creditCountWords(shown, total, query) {
  const all = total.toLocaleString('en-GB');
  if (!searchWords(query).length) return `All ${all} photos`;
  if (!shown) return `No photo matches “${String(query).trim()}”.`;
  return `${shown.toLocaleString('en-GB')} of ${all} ${pluralWord(total, 'photo')}`;
}
