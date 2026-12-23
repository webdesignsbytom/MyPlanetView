// Dev only (the hero lab, pages/dev/HeroLabPage.jsx): the home page's top drawn other ways (22 Dec
// 2026, the user's wish: "hate the home page hero. make a new dev page, and design some radically
// different heros for me"; the same day, the user's verdict: only "Camera roll to map" kept, "this
// need to look like part of the site", so the rest are drawn from the site's own parts: About's
// top, its deckle-edged prints, postmarks and country stamps, the stub tickets and the home page's
// pictures of the site). Each is components/heroLab/LabHeroes.jsx's by its id.
import { CompanyTagLine } from '@/utils/constants/constants';
import { homeHero } from '@/utils/data/homeData';

export const HERO_DESIGNS = Object.freeze([
  {
    id: 'roll',
    name: 'Camera roll to map (kept)',
    about: 'The one you kept, as it was: a heap of photos tipped out of a camera roll on the left, the same photos sorted onto a small world map on the right, an arrow between, the words across the top.',
  },
  {
    id: 'prints',
    name: 'About’s top, made for home',
    about: 'The About page’s top for the home page: the site’s name between gold lines, the title in big capitals over the gold swash, the line in italics, the buttons, then four travel photos on deckle-edged prints in a row with postmarks and country stamps.',
  },
  {
    id: 'product',
    name: 'Words beside your map',
    about: 'The words on the left as the home page’s sections start, with the four things it does in a navy ticket; on the right the real world map on a big print, a travel photo over its corner, a postmark and a stamp, as the sections lay their pictures.',
  },
  {
    id: 'ticket',
    name: 'One big ticket',
    about: 'The whole top one of About’s tickets: the stub with its globe stamp, number and barcode, the words in the ticket’s gold and cream, and two prints tucked in on the right with a postmark.',
  },
  {
    id: 'frame',
    name: 'Photos either side',
    about: 'The words in the middle with prints scattered down both sides, as the bucket list’s and FAQ’s tops lay theirs, postmarks and stamps over their corners. On a phone the prints sit in a row under the words.',
  },
  {
    id: 'list',
    name: 'Four tickets beside the words',
    about: 'The words on the left; on the right Keep, Share, Plan and Collect as four slim tickets, the kind the site’s lists use, each with its stamp, its line and one of the home page’s photos.',
  },
  {
    id: 'stamped',
    name: 'Your map, with photos round it',
    about: 'The words in the middle, then the real world map on one wide print, a travel photo tucked over each corner, postmarks and country stamps on its edges.',
  },
  // More in the way of 2, 3, 5 and 7 (22 Dec 2026, the user's wish: "i like 7,5,3 and 2. use them
  // as examples and make more, also make some in blue backgorunds")
  {
    id: 'fan',
    name: 'Prints fanned out',
    about: 'The words in the middle, then five prints fanned out like a hand of cards, the real world map in the middle of them and two travel photos either side, a postmark and stamps over them.',
  },
  {
    id: 'collage',
    name: 'Words beside a collage',
    about: 'The words on the left as in 3; on the right the real world map with three travel photos tucked over its corners, as 7 lays them, a postmark and stamps on top.',
  },
  {
    id: 'mirror',
    name: 'Your map on the left',
    about: '3 the other way round: the map print and its photo on the left, the words and the four things on the right.',
  },
  {
    id: 'strip',
    name: 'Your map with snapshots along its foot',
    about: 'The words in the middle, the real world map on a wide print, and five small travel photos in a row overlapping its bottom edge, each tilted its own way.',
  },
  // On the site's navy, as its bar and footer are, in light and dark mode alike: the words gold and
  // cream, the stamps in their cream ink, the postmarks gold
  {
    id: 'prints-navy',
    hero: 'prints',
    navy: true,
    name: 'Blue: About’s top, made for home',
    about: '2 on the site’s navy: the title gold, the words cream, the four prints in a row under them, the stamps in cream ink and the postmarks gold.',
  },
  {
    id: 'product-navy',
    hero: 'product',
    navy: true,
    name: 'Blue: words beside your map',
    about: '3 on the navy: the four things listed straight on the navy with their gold rings, the map print and its photo on the right.',
  },
  {
    id: 'frame-navy',
    hero: 'frame',
    navy: true,
    name: 'Blue: photos either side',
    about: '5 on the navy: the words in the middle, the prints down both sides.',
  },
  {
    id: 'stamped-navy',
    hero: 'stamped',
    navy: true,
    name: 'Blue: your map, with photos round it',
    about: '7 on the navy: the map print with a photo over each corner, under the words.',
  },
  {
    id: 'fan-navy',
    hero: 'fan',
    navy: true,
    name: 'Blue: prints fanned out',
    about: 'The fan of prints (8) on the navy.',
  },
  {
    id: 'collage-navy',
    hero: 'collage',
    navy: true,
    name: 'Blue: words beside a collage',
    about: 'The words beside the map and its photos (9) on the navy.',
  },
  // Each built a new way, still from the site's own parts (23 Dec 2026, the user's wish: "those are
  // kinda just the same thing but in blue. add some more. go a bit different. try some new things")
  {
    id: 'halves',
    bleed: true,
    name: 'Navy and paper, side by side',
    about: 'The top split down the middle: the words on the navy leather on the left, the prints on the paper on the right, the map print reaching across onto the navy.',
  },
  {
    id: 'bigmap',
    name: 'Your map, big, with the words on a card',
    about: 'The real world map on one big print across most of the top, and the words on the site’s card (navy, cream in dark mode) laid over its left side, two travel photos tucked round the map’s edges.',
  },
  {
    id: 'wall',
    navy: true,
    name: 'A wall of photos',
    about: 'Twenty travel prints hung in rows on the navy like a gallery wall, each a little crooked, and the words on the site’s card in the middle of them.',
  },
  {
    id: 'atlas',
    name: 'Words over a faint world map',
    about: 'The world drawn faintly across the paper like an atlas’s page, the words in the middle over it, and travel photos pinned beside the places they show, a red pin on each, as the map page marks them.',
  },
  {
    id: 'route',
    navy: true,
    name: 'A flight path through your photos',
    about: 'The words on the left; on the right a dashed gold flight path, as the site’s bar draws one, winding down through four travel photos, each with its place and year, a plane at the end.',
  },
  {
    id: 'numbers',
    name: 'Your travels in numbers',
    about: 'The words on the left; on the right one of the site’s tickets with a map’s travels in big gold numbers (countries, photos, trips, stamps), two travel photos tucked behind its top edge.',
  },
  {
    id: 'seal',
    name: 'Framed, with the passport office’s seal',
    about: 'The words inside a double gold frame on the paper, the passport office’s seal over its top edge, and four travel photos tucked behind its corners.',
  },
  {
    id: 'inline',
    name: 'Photos between the words',
    about: 'The tag line huge, with travel photos set in between its words (“Picture [Fuji] your [Railay] travel.”), then the title, the swash, the words and the buttons smaller under it.',
  },
  // 24 Dec 2026, the user's wish: "use the design from 17, the background map outline from 21, add
  // more stamps around the images"
  {
    id: 'collage-atlas',
    navy: true,
    name: 'Blue collage over the faint world, stamped',
    about: '17’s words beside the map and its photos on the navy, with 21’s faint world map behind the whole top and eight stamps round the photos: four postmarks and four city stamps (Tokyo, Kyoto, Cusco, Chiang Mai), each its own shape.',
  },
  // 24 Dec 2026, the user's wish: "copy that and make another one. try and write some stuff on
  // tickets like this [the year in travel's slim tickets]. not the titles but little stuff. or have
  // the buttons on them. then have the map going to the top of the page"
  {
    id: 'collage-tickets',
    navy: true,
    name: 'Blue collage, the little things on tickets',
    about: '26 with its faint world map from the very top, under the bar, and the words under the title in pieces on three of the site’s slim navy tickets (Sort, Share, Free on their stubs).',
  },
  // 24 Dec 2026, the user's words: "make anoher one with these in their normal blue colour and then
  // one with them in the cream /white colour" and "dont llike the red" (the burgundy stubs, gone)
  {
    id: 'collage-buttons',
    navy: true,
    name: 'Blue collage, the buttons on navy tickets',
    about: '26 with its faint world map from the very top, under the bar, and each button on a slim ticket of its own in the site’s navy (Start, Tour on their stubs), a little line over it.',
  },
  {
    id: 'collage-buttons-cream',
    navy: true,
    name: 'Blue collage, the buttons on cream tickets',
    about: '28 with the tickets in the cream the site’s cards take in dark mode.',
  },
  // 24 Dec 2026, the user's words: "love 27 can i see with a dark outline around the map and one
  // with a light but faded outline around the map"
  {
    id: 'collage-tickets-dark-edge',
    navy: true,
    name: '27, the faint map with a dark outline',
    about: '27 with every country of the faint world map behind it edged in a dark navy line.',
  },
  {
    id: 'collage-tickets-light-edge',
    navy: true,
    name: '27, the faint map with a light, faded outline',
    about: '27 with every country of the faint world map behind it edged in a faded cream line.',
  },
  // 24 Dec 2026, the user's words: "love 31 but can we have the countries a little darker. the light
  // outline makes it a bit too brigh. do a new one"
  {
    id: 'collage-tickets-dark-land',
    navy: true,
    name: '31, the countries a little darker',
    about: '31 with the countries filled a shade darker than the navy, not lighter, under the same faded cream outline.',
  },
]);

// The navy the blue designs stand on, in light and dark mode alike (the hero lab's frame draws it,
// with the leather's grain): the ground's colours set to the leather's, as dark mode sets them on a
// page (styles/index.css atlas-page), so the words drawn on it are gold and cream
export const NAVY_BAND =
  'bg-(--atlas-night) [--ground-ink:var(--atlas-cream)] [--ground-title:var(--atlas-title)] [--ground-gold:var(--atlas-gold)] [--ground-muted:var(--atlas-muted)] text-ground-ink';

// The words every design uses: the home page's own (utils/data/homeData.js homeHero), in About's
// order: the site's name, the title in capitals with "on your own world map" under it (the home
// page's h1 whole), the site's tag line in bold italics (the same day, the user's wish: "you dont
// use my tag line 'picture your travel' on any of them"), the words under it
export const HERO_WORDS = Object.freeze({
  kicker: 'My Planet View',
  title: `${homeHero.titleTop} ${homeHero.titleMain}`,
  under: homeHero.titleBottom,
  tagline: CompanyTagLine,
  // The home page's words under its tag line until 24 Dec 2026 (its tickets since)
  lede: 'Every photo sorted by country and trip, and shared privately with the people you choose. Free to start, with nothing to install.',
  cta: homeHero.cta,
  second: 'See how it works',
});

// What it does, in the home page's four words (homeHero.tagline), each with a line
export const HERO_THINGS = Object.freeze([
  { id: 'keep', name: 'Keep', line: 'Every photo in the country and trip it belongs to', photo: '392' },
  { id: 'share', name: 'Share', line: 'Privately, with only the people you choose', photo: '764' },
  { id: 'plan', name: 'Plan', line: 'Your next trip on the same map', photo: '604' },
  { id: 'collect', name: 'Collect', line: 'Passport stamps, badges and landmarks', photo: '818' },
]);
