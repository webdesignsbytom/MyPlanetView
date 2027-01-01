// A short stand-in for the credits (the whole list is nearly two thousand rows), as
// utils/credits/loadCredits.js gives them: each section and group with its cover photo, and the
// countries with their keys. Shared by the credits pages' tests.

export const item = (id, name, extra = {}) => ({
  id,
  name,
  place: '',
  word: 'Photo',
  author: `${name} photographer`,
  licence: 'CC BY-SA 4.0',
  licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
  source: `https://commons.wikimedia.org/wiki/File:${name.replace(/ /g, '_')}.jpg`,
  picture: { avif: '', webp: `/local-media/${id}.webp`, src: `/local-media/${id}.webp` },
  note: null,
  link: null,
  ...extra,
});

const globe = item('home:globe', 'The Earth on the home page’s globe', {
  word: 'Picture',
  licence: 'CC BY 4.0',
  licenceUrl: 'https://creativecommons.org/licenses/by/4.0/',
  source: 'https://www.solarsystemscope.com/textures/',
  author: 'Solar System Scope',
  picture: null,
  note: 'Made into a globe and colour graded.',
});
const fuji = item('home:fuji', 'Mount Fuji, Japan', { place: 'The home page' });
const eiffel = item('landmark:eiffel-tower', 'Eiffel Tower', { note: 'Also on postcard fronts, cropped.' });
const louvre = item('landmark:louvre', 'Louvre');
const angkor = item('landmark:angkor-wat', 'Angkor Wat', { licence: 'Public domain', licenceUrl: '' });
const fete = item('festival:fr-fete-de-la-musique', 'Fête de la Musique', { link: { to: '/travel/europe/france', label: 'France guide' } });

export const SECTIONS = [
  {
    id: 'home',
    title: 'The home page',
    where: 'The globe, and the photos its cards open.',
    cover: fuji,
    groups: [{ id: 'home-page', title: null, cover: fuji, entries: [globe, fuji] }],
  },
  {
    id: 'landmarks',
    title: 'Landmarks',
    where: 'On the map’s landmark cards.',
    byCountry: true,
    cover: angkor,
    groups: [
      { id: 'landmarks-kh', key: 'cambodia', title: 'Cambodia', cover: angkor, entries: [angkor] },
      { id: 'landmarks-fr', key: 'france', title: 'France', cover: louvre, entries: [eiffel, louvre] },
    ],
  },
  {
    id: 'festivals',
    title: 'Festivals',
    where: 'In the country guides.',
    byCountry: true,
    cover: fete,
    groups: [{ id: 'festivals-fr', key: 'france', title: 'France', cover: fete, entries: [fete] }],
  },
];

export const ALL_IDS = ['home:globe', 'home:fuji', 'landmark:angkor-wat', 'landmark:eiffel-tower', 'landmark:louvre', 'festival:fr-fete-de-la-musique'];

// The credits' tiles on the page, by their credit's id
export const row = (id) => document.querySelector(`[data-credit="${id}"]`);
export const shownIds = () => [...document.querySelectorAll('[data-credit]')].map((el) => el.getAttribute('data-credit'));
// The cards that open the credits' pages, by their id
export const cardIds = () => [...document.querySelectorAll('[data-credit-card]')].map((el) => el.getAttribute('data-credit-card'));
export const card = (id) => document.querySelector(`[data-credit-card="${id}"]`);
