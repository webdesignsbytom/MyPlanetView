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
]);

// The words every design uses: the home page's own (utils/data/homeData.js homeHero), in About's
// order: the site's name, the title in capitals with "on your own world map" under it (the home
// page's h1 whole), the site's tag line in bold italics (the same day, the user's wish: "you dont
// use my tag line 'picture your travel' on any of them"), the words under it
export const HERO_WORDS = Object.freeze({
  kicker: 'My Planet View',
  title: `${homeHero.titleTop} ${homeHero.titleMain}`,
  under: homeHero.titleBottom,
  tagline: CompanyTagLine,
  lede: `${homeHero.lede} Free to start, with nothing to install.`,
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
