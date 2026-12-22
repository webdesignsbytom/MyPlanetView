// Dev only (the hero lab, pages/dev/HeroLabPage.jsx): the home page's top drawn radically different
// ways (22 Dec 2026, the user's wish: "hate the home page hero. make a new dev page, and design
// some radically different heros for me"). Each is components/heroLab/LabHeroes.jsx's by its id.

export const HERO_DESIGNS = Object.freeze([
  {
    id: 'map',
    name: 'The map is the hero',
    about: 'Your own world map across the whole top: the places been to lit gold, travel photos pinned to where they were taken, joined by red string as on a corkboard, the words on a burgundy ribbon in a corner.',
  },
  {
    id: 'passport',
    name: 'An open passport',
    about: 'A passport lying open on the leather: the left page its holder’s details and the words, the right page filling with country stamps as they come down one after another.',
  },
  {
    id: 'pass',
    name: 'One giant boarding pass',
    about: 'The whole top one boarding pass, from your camera roll to your own world map: passenger, class, gate and seat as its fields, a dashed flight path with a plane, and “Board now” on its stub.',
  },
  {
    id: 'board',
    name: 'Departures board',
    about: 'An airport’s departures board as wide as the screen, places flapping in letter by letter with how many photos each has, the words over it in big gold capitals.',
  },
  {
    id: 'roll',
    name: 'Camera roll to map',
    about: 'Before and after: on the left a heap of photos tipped out of a camera roll, on the right the same photos sorted onto a small world map, an arrow between, the words across the top.',
  },
  {
    id: 'letters',
    name: 'Words full of photos',
    about: 'A vintage “Greetings from” postcard as the top: “YOUR WORLD” in huge block letters, each word cut out of a travel photo, a ribbon over them and the words in small under them.',
  },
  {
    id: 'scrapbook',
    name: 'Scrapbook spread',
    about: 'A scrapbook’s page on brown card: photos taped down at angles with captions written under them, a ticket stub, a postmark, the words on a strip of label tape.',
  },
  {
    id: 'cover',
    name: 'Travel magazine cover',
    about: 'One photo across the whole top as a magazine’s cover: the site’s name as its masthead, its cover lines down the left, a round “Free to start” sticker, and a barcode in the corner.',
  },
]);

// The words every design uses, as the home page's message has it: a private travel photo album,
// organised on your own world map (docs/business/SELLING-POINTS.md)
export const HERO_WORDS = Object.freeze({
  title: 'Your travel photo album, on your own world map',
  short: 'Every trip, every photo, on a map that’s yours.',
  lede: 'Mark the countries you’ve been to, put your photos where you took them and keep it private until you share it. Free to start, no app to install.',
  cta: 'Start your free map',
  second: 'See how it works',
});
