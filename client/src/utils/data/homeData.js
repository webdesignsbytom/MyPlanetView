// The home page's words below its hero (21 Dec 2026, the user's plan: docs/business/SELLING-POINTS.md
// "The message" and "The home page"). A travel photo album first, shared privately with the people
// you choose, organised on your own world map; then planning, the moments you only get once, the
// fun of collecting, keepsakes, the plans and a few questions. Every claim is something the site
// does on the plan it's said of (the SEO playbook's C8): never "app", never "all your photos" on
// the free plan, never a rival's name, no em or en dashes. The numbers are checked against the
// site's own data by tests/unit/utils/data/homeData.test.js.
import { CompanyName, CompanyTagLine } from '../constants/constants.js';

// The site's own numbers the words give
export const HOME_NUMBERS = Object.freeze({
  landmarks: 1366,
  heritageSites: 1273,
  wildlife: 129,
  wonders: 50,
  journeys: 58,
  familyMax: 20,
  freeMaps: 3,
  posterMaxCm: 150,
});

const count = (n) => n.toLocaleString('en-GB');
// A small number in words, as a sentence writes it: "three maps"
const inWords = (n) => ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n] ?? count(n);

// The hero's words (components/home/HomeHero.jsx): the h1 in three parts, read as one line, and
// the site's tag line under it (24 Dec 2026, the user's pick from the hero lab)
export const homeHero = {
  titleTop: 'Your travel',
  // Typed in one style of capitals (26 Dec 2026, the SEO review's section 5, at the user's word):
  // the screen shows "YOUR TRAVEL PHOTO ALBUM" either way (`uppercase`), but search engines read
  // the letters as typed, and Google sometimes shows an h1 as a result's title
  titleMain: 'photo album',
  titleBottom: 'on your own world map',
  tagline: CompanyTagLine,
  cta: 'Start Your Free Map',
  ctaSignedIn: 'Open Your Travel Map',
  // The second button, to the About page
  second: 'See how it works',
};

// What the site does, in short, each on a slim ticket under the tag line: a word on its stub, a
// line and a small line under it (the claims the page makes below: the album's search, how it's
// shared, the free map)
export const homeHeroTickets = Object.freeze([
  { id: 'sort', stub: 'Sort', line: 'Every photo on its country and trip', small: 'Search by place, landmark or tag' },
  { id: 'share', stub: 'Share', line: 'Privately, with the people you choose', small: 'By email or by link' },
  { id: 'free', stub: 'Free', line: 'Free for as long as you like', small: 'No card, nothing to install' },
]);

// What the site is, straight under the hero
export const homeIntroduction = {
  kicker: 'What it is',
  title: 'A travel photo album for everyone',
  paragraphs: [
    `${CompanyName} is a travel photo album organised on your own map of the world. Every photo finds its country and its trip, so your travels are always sorted and ready to look back on, whether you went last week or twenty years ago.`,
    // The kinds of map (21 Dec 2026, the user's wish: "we dont mention much about have solo, couple or family maps")
    `Make a map just for you, one for the two of you, or a family map for up to ${HOME_NUMBERS.familyMax} people. Each adult has their own login, children don’t need an account, and everyone on the map shares one passport. You can keep ${inWords(HOME_NUMBERS.freeMaps)} maps free, so your solo adventures and your family holidays each have a map of their own.`,
    'Share the whole album privately with the people you choose, by a link they open straight away. Plan your next adventure on the same map, tick off the moments you only get once, and fill a passport with stamps as you go.',
    'Your map is free for as long as you like. It works in the browser on your phone, tablet or computer, so there is nothing to install.',
  ],
};

// Who it's for, straight after "What it is" (components/home/HomeAudience.jsx; 1 Jan 2027, the
// user's wish: "a little section on the home page saying we do accounts for solo, couples and
// families", then "we just need the cards and a short title"): a card for each kind of map, its
// icon by name (utils/home/homeIcons.js)
export const homeAudience = {
  title: 'However you travel',
  cards: [
    {
      id: 'solo',
      icon: 'user',
      title: 'Just you',
      text: 'Your own map of everywhere you’ve been, with a passport to fill that’s yours alone.',
    },
    {
      id: 'couple',
      icon: 'userPlus',
      title: 'The two of you',
      text: 'One map for you both, each with your own login, and one passport you fill together.',
    },
    {
      id: 'family',
      icon: 'users',
      title: 'Your family',
      text: `Up to ${HOME_NUMBERS.familyMax} people on one map. Each adult has their own login, children don’t need an account, and everyone shares one passport.`,
    },
  ],
};

// The features, each a row of words beside pictures of the site (components/home/HomeFeature.jsx).
// `points` are short lines with an icon each (`icon`, utils/data/svgIcons.js by name); `shots`
// the pictures, the first the bigger (utils/home/homeShots.js keys), each with what it shows;
// `postmark` the postmark on them and `stamp`, where a picture shows a country, its country stamp
// from the map's loading screen (22 Dec 2026, the user's wish: "a combination of these country
// stamps and the little stamps ... relevant to the page")
export const homeFeatures = [
  {
    id: 'album',
    // Its own place, further right and up, off the album's buttons (24 Dec 2026, the user's wish:
    // "right and up a bit"; the other rows keep theirs)
    postmark: { top: 'PHOTO', bottom: 'ALBUM', middle: 'globe', ink: 'red', place: 'right-[4%] -top-10 rotate-12' },
    // France's country stamp, as its second picture shows France (22 Dec 2026)
    stamp: { code: 'FR', ink: 'green' },
    kicker: 'Your photo album',
    title: 'Your travel album, organised by your map',
    paragraphs: [
      'Add your photos and each one goes to the country it was taken in and the trip it belongs to. Browse by place, by trip or by date, search by tag, or sit back with a slideshow of everywhere you have been.',
      'Years of holidays stop being one long camera roll. They become your travels, country by country, trip by trip.',
    ],
    points: [
      { icon: 'camera', text: 'Photos placed by where they were taken' },
      { icon: 'map', text: 'An album for every country and every trip' },
      { icon: 'tags', text: 'Search by place, landmark or tag' },
      { icon: 'folder', text: 'Scan a whole folder of photos at once' },
    ],
    shots: [
      { key: 'album', alt: 'The photo album by country: an album for every country, with its photos and years' },
      { key: 'country', alt: 'France on the map: its travel poster, a slideshow and the moments there' },
    ],
  },
  {
    id: 'share',
    // Yellow, and New York's city stamp in green across the slideshow's corner (24 Dec 2026, the
    // user's wishes)
    postmark: { top: 'SENT WITH', bottom: 'LOVE', middle: 'plane', ink: 'yellow', place: 'left-[4%] -top-10 -rotate-12' },
    // (a quarter bigger than first drawn, round the same middle; the user's wish, the same day)
    extras: [{ city: { code: 'US', place: 'NEW YORK' }, ink: 'green', rotate: 8, place: 'left-[43%] bottom-[4%] w-[32.5%]' }],
    kicker: 'Shared privately',
    title: 'Share it privately, with the people you choose',
    paragraphs: [
      'Your photos stay private until you share them. Invite people by email, or send a link you can turn off whenever you like; links never show up in search results. They open it straight away, with nothing to install and no account to make. Your photos are yours: we never own them, sell them or use them for advertising.',
      'No feed, no likes, no strangers. Share the whole trip, the funny and blurry ones too, not just the one perfect shot.',
    ],
    points: [
      { icon: 'link', text: 'A link that opens straight away, no account needed' },
      { icon: 'shield', text: 'Turn a link off, or make a new one, any time' },
      { icon: 'pin', text: 'Where a photo was taken shown only to your map’s editors' },
      { icon: 'users', text: `One map for a couple or a family of up to ${HOME_NUMBERS.familyMax}, each adult with their own login` },
    ],
    shots: [
      { key: 'share', alt: 'Sharing a map: its link, and who can open it' },
      { key: 'slideshow', alt: 'A slideshow of a map’s photos, playing full screen' },
    ],
  },
  {
    id: 'plan',
    // City stamps of the trip's stops, Marrakesh's orange where the postmark was and Havana's red
    // on the map's lower corner (24 Dec 2026, the user's wish), then twice as big round the same
    // middles (the same day, the user's wish)
    extras: [
      { city: { code: 'MA', place: 'MARRAKESH', shape: 'diamond' }, ink: 'orange', rotate: 10, place: 'right-[-1%] -top-12 w-[44%]' },
      { city: { code: 'CU', place: 'LA HABANA' }, ink: 'deep', rotate: -8, place: 'left-[-6%] bottom-[-8%] w-[48%]' },
    ],
    kicker: 'Trips and plans',
    title: 'Plan your next adventure',
    paragraphs: [
      'Plan trips stop by stop, keep a bucket list, and find when each country is at its best in our country guides. Scan a boarding pass to log a flight, and count down the days to the next one.',
      'Planned trips show on your map in a colour of their own, so the places still to come sit beside the places you have been.',
    ],
    points: [
      { icon: 'route', text: 'Trips with their stops, dates and the people who went' },
      { icon: 'check', text: 'A bucket list you tick off with a photo and a story' },
      { icon: 'plane', text: 'A flight log filled in from your boarding pass' },
      { icon: 'compass', text: 'When to go, country by country' },
    ],
    shots: [
      { key: 'trip', alt: 'A trip around the world on its own map, each stop numbered' },
      { key: 'bucket', alt: 'A bucket list, two things ticked off' },
    ],
    guidesLink: 'Browse the country guides',
  },
  {
    id: 'moments',
    postmark: { top: 'ONCE IN A', bottom: 'LIFETIME', middle: 'mountains', ink: 'green' },
    // Kenya's country stamp, for the safari in its first picture (22 Dec 2026)
    stamp: { code: 'KE', ink: 'orange' },
    kicker: 'Moments',
    title: 'The moments you only get once',
    paragraphs: [
      `Tick off a lion on safari, the northern lights or crossing the equator from Life’s One Shots: ${HOME_NUMBERS.wildlife} animals, ${HOME_NUMBERS.wonders} of nature’s wonders and ${HOME_NUMBERS.journeys} journeys. Add the big days too, a wedding, a new baby, a move abroad, each in its place on your map.`,
      'Your timeline puts it all in order, from the place you were born to the trip you are planning next.',
    ],
    points: [
      { icon: 'binoculars', text: 'Wildlife, nature’s wonders and journeys to tick off' },
      { icon: 'clock', text: 'A timeline of your trips and life’s big days' },
      { icon: 'pin', text: 'Pin a moment to the exact spot it happened' },
      { icon: 'eyeOff', text: 'Keep any moment hidden from viewers' },
    ],
    shots: [
      { key: 'oneshots', alt: 'Life’s One Shots: animals seen on safari, two ticked off' },
      { key: 'timeline', alt: 'The timeline, from two births to a first trip together' },
    ],
  },
];

// Collecting: words, then a gallery of pictures with captions (components/home/HomeCollect.jsx)
export const homeCollect = {
  id: 'collect',
  kicker: 'Collect the world',
  title: 'Collect the world as you go',
  paragraphs: [
    `Every country stamps your passport, and so does every landmark you visit: ${count(HOME_NUMBERS.landmarks)} of them, every World Heritage Site among them, many standing on the country maps as little 3D models. Your flights fill a page of airport stamps, and your stats count the countries, continents, days away and distance travelled.`,
    'Badges and medals mark each milestone, goals keep you going, and the map itself can be yours alone: Starry night, an old map, black and white, or your own colours.',
  ],
  shots: [
    { key: 'passport', caption: 'A passport, stamped for every country and landmark', alt: 'The passport open at France, its entry stamp and landmark stamps' },
    { key: 'countrymap', caption: 'Every country on its own map, with little 3D landmarks', alt: 'The United States on its own map, each state coloured in, with its landmark models' },
    { key: 'stats', caption: 'Your travels in numbers', alt: 'The travel statistics: the share of the world seen, countries, continents and more' },
    { key: 'flights', caption: 'Airport stamps from your flight log', alt: 'The flight log: flights, miles flown and a rubber stamp for every airport' },
    { key: 'badges', caption: 'Badges, goals and medals', alt: 'The Ten countries badge’s share card: a badge for each of the ten countries, and the map’s 20 countries, 5 continents and 25 landmarks on its stub' },
    { key: 'starry', caption: 'Map styles, from Starry night to an old map', alt: 'The world map in the Starry night style' },
  ],
  dailyLink: 'Guess today’s landmark in our daily game',
};

// Keepsakes, a feature row like the others
export const homeKeepsakes = {
  id: 'keepsakes',
  // Further up and right than the rows' own place (24 Dec 2026, the user's wish)
  postmark: { top: 'WISH YOU', bottom: 'WERE HERE', middle: 'plane', ink: 'red', place: 'right-[4%] -top-10 rotate-12' },
  // Rome's city stamp in green under the poster, and an orange postmark between the poster and the
  // postcard (24 Dec 2026, the user's wish)
  extras: [
    // (75% bigger than first drawn and a touch lower; the user's wish, the same day)
    { city: { code: 'IT', place: 'ROME' }, ink: 'green', rotate: -6, place: 'left-[9%] bottom-[3%] w-[42%]' },
    { top: 'PAR AVION', bottom: 'AIR MAIL', middle: 'globe', ink: 'orange', place: 'right-[-1%] top-[37%] w-[18%] -rotate-12' },
  ],
  kicker: 'Keepsakes',
  title: 'Turn your travels into keepsakes',
  paragraphs: [
    'Make a poster of your map ready to print, send a postcard from anywhere you have been, and get your year in travel every December.',
    'They are free on every plan, and each one is made from your own map and photos.',
  ],
  points: [
    { icon: 'print', text: `Print-ready posters, any size up to ${HOME_NUMBERS.posterMaxCm} cm` },
    { icon: 'envelope', text: 'Postcards by link, kept forever' },
    { icon: 'calendar', text: 'Your year in travel, each December and January' },
    { icon: 'image', text: 'Pictures of your map to share' },
  ],
  shots: [
    { key: 'poster', alt: 'A poster of the map, ready to download and print' },
    // Japan's card, on the user's photo of Fuji and the Chureito pagoda (24 Dec 2026, the user's pick)
    { key: 'postcard', alt: 'A postcard from Japan, Mount Fuji behind a pagoda in cherry blossom, sent by link' },
  ],
};

// The free map, a banner between the features (common/CallToAction with the world map)
export const homeFree = {
  kicker: 'Economy class',
  title: 'Your map is free',
  text: 'Colour in every country you have been to, add your photos and share them, free for as long as you like. No card, nothing to install.',
  link: 'Start your free map',
  // Short, so it fits beside "Compare plans" on one line (the FAQ's banner's)
  linkSignedIn: 'Open map',
  secondLink: 'Compare plans',
};

// The plans, three tickets (components/home/HomePlans.jsx); their numbers come from the plans
export const homePlans = {
  kicker: 'Plans',
  title: 'Start free. Keep everything when you are ready.',
  intro:
    'Economy is free for good. Business and First Class keep many more photos of each country at full quality, with your originals and no ads, and you can try either free for 30 days once you have signed up.',
  link: 'Start your free map',
  linkSignedIn: 'Open your map',
  secondLink: 'Compare the plans',
};

// What members say: only real quotes (utils/data/membersSayData.js), so nothing until there are some
export const homeMembers = { title: 'What members say' };

// A few questions, each answered shortly (the FAQ answers them in full)
export const homeQuestions = {
  title: 'Questions, answered',
  intro: 'The things people ask before they start their map.',
  items: [
    {
      id: 'free',
      question: 'Is it free?',
      answer:
        'Yes. Your map is free for as long as you like: colour in every country, add 30 photos of each one, share it, and make posters and postcards. Business and First Class keep more photos at full quality, and you can try either free for 30 days.',
    },
    {
      id: 'private',
      question: 'Who can see my photos?',
      answer:
        'Only you, until you share them. Then only the people you invite, or the people you send a link to. Links never appear in search results, and you can turn one off at any time. The exact place a photo was taken is shown only to people who can edit your map. Your photos are yours: we never own them, sell them or use them for advertising.',
    },
    {
      id: 'install',
      question: 'Do I need to download anything?',
      answer: `No. ${CompanyName} is a website, so it works in the browser on your phone, tablet or computer. On your phone you can add it to your home screen, where it opens full screen with its own icon, just like an app.`,
    },
    {
      id: 'family',
      question: 'Can my family share one map?',
      answer: `Yes. A couple’s map is for two and a family map for up to ${HOME_NUMBERS.familyMax}. Each adult has their own login, children don’t need an account, and everyone shares one passport.`,
    },
    {
      id: 'stop-paying',
      question: 'What happens to my photos if I stop paying?',
      answer:
        'Nothing is deleted. Every map and photo stays, originals included; a country over the free plan’s limit just takes no more photos until you upgrade again.',
    },
  ],
  more: 'Read the full FAQ',
};

// The closing banner (common/CallToAction)
export const homeCta = {
  title: 'Start your travel album today',
  text: 'Colour in your first countries, add a few photos and send the link to someone you love. It is free, and there is nothing to install.',
  signedInTitle: 'Back to your travels',
  signedInText: 'Your map is waiting: add the photos from your last trip, tick off a landmark or plan the next one.',
  link: 'Start your free map',
  linkSignedIn: 'Open map',
  secondLink: 'Compare plans',
};
