// The home page's travel photos: twenty places, first the turning globe's cards (29 Nov to 24 Dec
// 2026), now the hero lab's (dev only) and, three of them, the home page's top (HOME_HERO_PHOTOS).
// Each is a country by its ISO 3166 numeric code (world-atlas's ids), a place there, a line about
// it, its [longitude, latitude], its photo and the photo's credit (each asks for its author's name
// and licence: the credits page shows them). The files' names are in src/assets/home/CREDITS.txt.
// And one more, not a country's: Wat Mangkon Kamalawat in Bangkok at Chinese New Year (id
// 'bangkok', a second for Thailand), beside the title since 25 Dec 2026, a copy of the Thailand
// guide's festival photo.
import photo036 from '@/assets/home/036.jpg';
import photo076 from '@/assets/home/076.jpg';
import photo152 from '@/assets/home/152.jpg';
import photo242 from '@/assets/home/242.jpg';
import photo250 from '@/assets/home/250.jpg';
import photo356 from '@/assets/home/356.jpg';
import photo360 from '@/assets/home/360.jpg';
import photo392 from '@/assets/home/392.jpg';
import photo410 from '@/assets/home/410.jpg';
import photo484 from '@/assets/home/484.jpg';
import photo504 from '@/assets/home/504.jpg';
import photo512 from '@/assets/home/512.jpg';
import photo554 from '@/assets/home/554.jpg';
import photo604 from '@/assets/home/604.jpg';
import photo740 from '@/assets/home/740.jpg';
import photo764 from '@/assets/home/764.jpg';
import photo804 from '@/assets/home/804.jpg';
import photo818 from '@/assets/home/818.jpg';
import photo840 from '@/assets/home/840.jpg';
import photo882 from '@/assets/home/882.jpg';
import photoBangkok from '@/assets/home/bangkok.jpg';

const PHOTOS = {
  '036': photo036,
  '076': photo076,
  '152': photo152,
  '242': photo242,
  '250': photo250,
  '356': photo356,
  '360': photo360,
  '392': photo392,
  '410': photo410,
  '484': photo484,
  '504': photo504,
  '512': photo512,
  '554': photo554,
  '604': photo604,
  '740': photo740,
  '764': photo764,
  '804': photo804,
  '818': photo818,
  '840': photo840,
  '882': photo882,
  bangkok: photoBangkok,
};

// The three on the home page's top (components/home/HomeHero.jsx; 24 Dec 2026, the user's pick from
// the hero lab): Mount Fuji, Machu Picchu and Railay Beach, round your world map
export const HOME_HERO_PHOTOS = Object.freeze(['392', '604', '764']);
// The two beside the title on phones and tablets, where the photo spread is still below the screen (25
// Dec 2026, the user's pick of Claude's ideas: "A photo beside the title", then "i want the two
// images you just mocked up"): Bangkok at Chinese New Year and the Iguaçu Falls (the user, the same
// day: "replace the two images you just added with these two", for Giza and Mont-Saint-Michel, then
// "replace the first image with this one", for Shark Bay), none of the photo spread's
export const HOME_TITLE_PHOTOS = Object.freeze(['bangkok', '076']);
// The four in the row between the members' words and the questions (components/home/HomeTravelRow.jsx;
// the same day, the user's wish: "a row of 4 images just like this from the challenges page"):
// Cuernos del Paine, Hawa Mahal, Uluru and the Mamanuca Islands, none of them the top's
export const HOME_ROW_PHOTOS = Object.freeze(['152', '356', '036', '242']);
// Every one the home page shows, each credited on the credits page
export const HOME_PAGE_PHOTOS = Object.freeze([...HOME_HERO_PHOTOS, ...HOME_TITLE_PHOTOS, ...HOME_ROW_PHOTOS]);

// The licences the photos are under
export const LICENCES = {
  'CC BY 2.0': 'https://creativecommons.org/licenses/by/2.0/',
  'CC BY-SA 2.0': 'https://creativecommons.org/licenses/by-sa/2.0/',
  'CC BY-SA 3.0': 'https://creativecommons.org/licenses/by-sa/3.0/',
  'CC BY-SA 4.0': 'https://creativecommons.org/licenses/by-sa/4.0/',
};

const COMMONS = 'https://commons.wikimedia.org/wiki/File:';

// Each photo's author, licence and page (Wikimedia Commons; Apia's is on English Wikipedia)
const CREDITS = {
  '036': ['Ek2030372672', 'CC BY-SA 4.0', `${COMMONS}ULURU.jpg`],
  '076': ['Mariordo (Mario Roberto Durán Ortiz)', 'CC BY-SA 4.0', `${COMMONS}Aerial_Foz_de_Igua%C3%A7u_26_Nov_2005.jpg`],
  '152': ['Natalia Reyes Escobar', 'CC BY-SA 4.0', `${COMMONS}Los_Cuernos_de_Torres_del_Paine.jpg`],
  '242': ['American at German Wikipedia', 'CC BY-SA 3.0', `${COMMONS}Mamanuca.jpg`],
  '250': ['Amaustan', 'CC BY-SA 4.0', `${COMMONS}Mont-Saint-Michel_vu_du_ciel.jpg`],
  '356': ['Chainwit.', 'CC BY-SA 4.0', `${COMMONS}East_facade_Hawa_Mahal_Jaipur_from_ground_level_%28July_2022%29_-_img_01.jpg`],
  '360': ['Riza Nugraha', 'CC BY 2.0', `${COMMONS}Bromo-Semeru-Batok-Widodaren.jpg`],
  '392': ['Suicasmo', 'CC BY-SA 4.0', `${COMMONS}View_of_Mount_Fuji_from_%C5%8Cwakudani_20211202.jpg`],
  '410': ['Korea.net / Korean Culture and Information Service', 'CC BY-SA 2.0', `${COMMONS}Seongsan_Ilchulbong_from_the_air.jpg`],
  '484': ['Daniel Schwen', 'CC BY-SA 4.0', `${COMMONS}Chichen_Itza_3.jpg`],
  '504': [
    'Petar Milošević',
    'CC BY-SA 4.0',
    `${COMMONS}Ksar_A%C3%AFt_Benhaddou%2C_Marocco_%28%D8%A3%D9%8A%D8%AA_%D8%A8%D9%86_%D8%AD%D8%AF%D9%88%D8%8C_%D8%A7%D9%84%D9%85%D8%BA%D8%B1%D8%A8%2C_%E2%B4%B0%E2%B5%A2%E2%B5%9C_%E2%B5%83%E2%B4%B0%E2%B4%B7%E2%B4%B7%E2%B5%93%29.jpg`,
  ],
  '512': ['Tristan', 'CC BY 2.0', `${COMMONS}Al_Alam_Palace.jpg`],
  '554': ['C.M. Lynch', 'CC BY-SA 3.0', `${COMMONS}Aoraki_Mount_Cook.JPG`],
  '604': ['Draceane', 'CC BY-SA 4.0', `${COMMONS}Machu_Picchu%2C_2023_%28012%29.jpg`],
  '740': ['David Evers', 'CC BY 2.0', `${COMMONS}Amazon_jungle_from_above.jpg`],
  '764': ['kallerna', 'CC BY-SA 3.0', `${COMMONS}Railay_Beach_5.jpg`],
  '804': ['Balkhovitin', 'CC BY-SA 3.0', `${COMMONS}%D0%9A%D0%B0%D1%80%D0%BF%D0%B0%D1%82%D1%81%D0%BA%D0%B8%D0%B9_05.jpg`],
  '818': ['KennyOMG', 'CC BY-SA 4.0', `${COMMONS}Pyramids_of_the_Giza_Necropolis.jpg`],
  '840': ['Navin75', 'CC BY-SA 2.0', `${COMMONS}Haleakala_crater_%281%29.jpg`],
  '882': ['Balou46', 'CC BY-SA 4.0', 'https://en.wikipedia.org/wiki/File:WS-apia-regierg.jpg'],
  bangkok: ['K.Phothiwijit', 'CC BY-SA 3.0', `${COMMONS}CHM_4202.jpg`],
};

const PLACES = [
  ['250', 'France', 'Mont Saint-Michel', 'A tidal island crowned by a medieval abbey.', -1.51, 48.64],
  ['804', 'Ukraine', 'Carpathian Mountains', 'Forested ridges in western Ukraine.', 24.5, 48.35],
  ['818', 'Egypt', 'Giza Plateau', 'Ancient pyramids on the edge of the desert.', 31.13, 29.98],
  ['512', 'Oman', 'Al Alam Palace', 'A royal palace on Muscat’s waterfront.', 58.59, 23.62],
  ['356', 'India', 'Hawa Mahal', 'Jaipur’s pink sandstone Palace of Winds.', 75.83, 26.92],
  ['764', 'Thailand', 'Railay Beach', 'Limestone cliffs rise above the Andaman Sea.', 98.84, 8.01],
  ['360', 'Indonesia', 'Mount Bromo', 'A volcanic cone in a vast sea of sand.', 112.95, -7.94],
  ['410', 'South Korea', 'Seongsan Ilchulbong', 'A volcanic crater on Jeju’s eastern coast.', 126.94, 33.46],
  ['392', 'Japan', 'Mount Fuji', 'A solitary volcanic peak above Honshu.', 138.73, 35.36],
  ['036', 'Australia', 'Uluru', 'A sandstone monolith in the Red Centre.', 131.04, -25.34],
  ['554', 'New Zealand', 'Aoraki / Mount Cook', 'The highest summit in the Southern Alps of New Zealand.', 170.14, -43.6],
  ['242', 'Fiji', 'Mamanuca Islands', 'Coral reefs fringe this Pacific island chain.', 177.1, -17.65],
  ['882', 'Samoa', 'Apia', 'Samoa’s capital sits on the north coast of Upolu.', -171.75, -13.83],
  ['840', 'United States', 'Haleakalā', 'A volcanic summit above the clouds on Maui.', -156.25, 20.71],
  ['484', 'Mexico', 'Chichén Itzá', 'A Maya city in the Yucatán Peninsula.', -88.57, 20.68],
  ['604', 'Peru', 'Machu Picchu', 'An Inca citadel high in the Andes.', -72.55, -13.16],
  ['152', 'Chile', 'Cuernos del Paine', 'Granite peaks in Chilean Patagonia.', -73.01, -50.99],
  ['740', 'Suriname', 'Rainforest canopy', 'Tropical forest covers much of the interior.', -56.5, 4.1],
  ['bangkok', 'Thailand', 'Wat Mangkon Kamalawat', 'Red lanterns for Chinese New Year in Bangkok’s Chinatown.', 100.51, 13.74],
  ['076', 'Brazil', 'Iguaçu Falls', 'Waterfalls thunder along the Argentine border.', -54.44, -25.69],
  ['504', 'Morocco', 'Aït Benhaddou', 'An earthen settlement on a former caravan route.', -7.13, 31.05],
];

export const HOME_PLACES = PLACES.map(([id, country, site, detail, lon, lat]) => {
  const [author, licence, source] = CREDITS[id];
  return {
    id,
    country,
    site,
    detail,
    point: [lon, lat],
    image: PHOTOS[id],
    credit: { author, licence, licenceUrl: LICENCES[licence], source },
  };
});
