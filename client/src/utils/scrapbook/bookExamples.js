// The filled-in pages the scrapbook's book picker shows (24 Dec 2026, the user's wish: "on a users
// first visit to the scrapbook page we need to have a component that lets them pick a style of
// scrap book they want. showing them some hard coded examples of filled out pages"): one country's
// page in each book, made up, with the landmarks' own Commons photos (utils/map/landmarkPhotos.js,
// credited on the credits page) and the country's travel poster. Landmarks by Wikidata item, each
// with the day it was "seen". Pure.
// Utils
import { countryName } from '@/utils/map/countries';
import { landmarkPhotoInfo } from '@/utils/map/landmarkPhotoInfo';
import { countryPageId } from './countryPages';

export const BOOK_EXAMPLES = Object.freeze({
  collage: {
    countryCode: 'IT',
    enteredOn: '2019-04-12',
    note: 'Gelato twice a day and no regrets.\nThe Colosseum at sunset took our breath away.\nNext time: the Amalfi Coast by boat.',
    landmarks: [
      ['Q10285', '2019-04-12'],
      ['Q189417', '2019-04-13'],
      ['Q212214', '2019-04-16'],
      ['Q3678423', '2019-04-19'],
      ['Q16913154', '2019-04-21'],
      ['Q179883', '2019-04-24'],
    ],
  },
  journal: {
    countryCode: 'JP',
    enteredOn: '2023-03-28',
    note: 'Cherry blossom everywhere we went.\nFuji came out of the clouds on our last morning.\nBullet trains, ramen, a thousand red gates.',
    landmarks: [
      ['Q874027', '2023-03-29'],
      ['Q1055749', '2023-03-31'],
      ['Q188754', '2023-04-02'],
      ['Q231140', '2023-04-03'],
      ['Q191763', '2023-04-04'],
      ['Q39231', '2023-04-07'],
    ],
  },
  night: {
    countryCode: 'GR',
    enteredOn: '2021-06-18',
    note: 'Island hopping with the whole family.\nWhite houses, blue domes, the best sunsets ever.\nThe monasteries of Meteora on their rocks!',
    landmarks: [
      ['Q131013', '2021-06-18'],
      ['Q17652439', '2021-06-20'],
      ['Q3125051', '2021-06-22'],
      ['Q129296', '2021-06-25'],
      ['Q173148', '2021-06-27'],
      ['Q876685', '2021-06-30'],
    ],
  },
  keepsake: {
    countryCode: 'PE',
    enteredOn: '2018-09-03',
    note: 'Four days on the Inca Trail to Machu Picchu.\nAltitude, llamas and the best coffee in Cusco.\nFlew over the Nazca Lines on the way home.',
    landmarks: [
      ['Q3320442', '2018-09-03'],
      ['Q28502997', '2018-09-05'],
      ['Q676203', '2018-09-09'],
      ['Q8343756', '2018-09-12'],
      ['Q2620036', '2018-09-14'],
      ['Q277540', '2018-09-16'],
    ],
  },
});

// A landmark's Commons photo as a stamp shows it (LandmarkStamp's `photo.thumbUrl`), or none
function thumbFor(photoData, landmark) {
  const info = landmarkPhotoInfo(photoData, landmark.slug);
  return info ? { thumbUrl: info.webp } : null;
}

/**
 * A book's example, ready to draw: `page` (a country page, as utils/scrapbook/countryPages.js makes
 * them, its sights the landmarks found in `landmarks`, the landmarks reply), `photos` (their Commons
 * photos, from `photoData`, useLandmarkPhotos's; none till it's loaded) and `note`. Landmarks not
 * in the reply are left out.
 */
export function bookExample(designId, landmarks, photoData) {
  const example = BOOK_EXAMPLES[designId] || BOOK_EXAMPLES.collage;
  const byWikidata = new Map((landmarks || []).map((landmark) => [landmark.wikidataId, landmark]));
  const found = example.landmarks.map(([wikidataId, day]) => [byWikidata.get(wikidataId), day]).filter(([landmark]) => landmark);
  // Each stamp with its landmark's photo in its middle, as the passport's (25 Dec 2026, the user's
  // wish: "dont the landmark stamps have a photo in the center like they do on the passport page")
  const sights = found.map(([landmark, day]) => ({
    kind: 'sight',
    id: landmark.id,
    landmarkId: landmark.id,
    name: landmark.name,
    countryCode: example.countryCode,
    isUnesco: Boolean(landmark.isUnesco),
    stampedOn: day,
    photoCount: 1,
    photo: thumbFor(photoData, landmark),
    moments: [],
  }));
  const photos = found
    .map(([landmark]) => {
      const info = landmarkPhotoInfo(photoData, landmark.slug);
      return info ? { id: landmark.id, avif: info.avif, webp: info.webp } : null;
    })
    .filter(Boolean);
  return {
    page: {
      kind: 'country',
      id: countryPageId(example.countryCode),
      name: countryName(example.countryCode),
      countryCode: example.countryCode,
      enteredOn: example.enteredOn,
      status: 'VISITED',
      sights,
    },
    photos,
    note: example.note,
  };
}
