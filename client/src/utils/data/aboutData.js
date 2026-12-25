// The About page's words (17 Dec 2026, the user's design and wish: "we need a good amount of text
// explaining the site for seo"). Every claim here is something the site does today
// (docs/business/SELLING-POINTS.md; the SEO playbook's C8): change the words when the site
// changes, and never add something not built. The numbers are checked against the data by
// tests/unit/utils/data/aboutData.test.js. It's a website, never called an app.
import { CompanyName, GUIDE_AUTHOR } from '../constants/constants.js';
import { PLANS } from '../constants/plans.js';
import { TRIAL_DAYS } from '../plans/trials.js';

// Landmarks to stamp and World Heritage Sites among them, the things in Life's One Shots and the
// most people on a family map (a test compares each with the data it counts)
export const ABOUT_NUMBERS = Object.freeze({ landmarks: 1366, heritageSites: 1273, oneShots: 180, familyMax: 20 });

const count = (n) => n.toLocaleString('en-GB');

// The page's top: its kicker, the one h1, a line in large italics and the words under it
export const aboutHero = {
  kicker: CompanyName,
  title: 'About us',
  tagline: 'We believe travel is more than seeing new places.',
  intro: `It is the stories you collect, the people you meet and the moments that stay with you long after you are home. ${CompanyName} keeps them all on one map.`,
};

// Why it exists
export const aboutStory = {
  kicker: 'Our story',
  title: `Why ${CompanyName} exists`,
  paragraphs: [
    `${CompanyName} started with a simple wish: to see every trip we had taken on one map, with the photos from each place in the right spot.`,
    'Travel photos tend to end up scattered across phones, old laptops and group chats. The trips blur together, and the photo of that one sunset is never where you look for it.',
    'So we made a map of the world that keeps them. Each country you visit lights up, your photos sit in the places they were taken, and the landmarks in them are matched for you. It is the map of your whole life of travel, not only the trip you are on: where you were born, where you have lived, every journey since and the places still on your list.',
  ],
};

// What it does, one card per part, in the order people use them; `links` go under a card's words
export const aboutFeatures = {
  kicker: 'What you can keep',
  title: 'Everything your travels leave behind, on one map',
  intro: `Trip trackers record the journey you are on. ${CompanyName} is the map of your whole life: every country, every photo and every year, kept for the people you travel with.`,
  items: [
    {
      id: 'map',
      title: 'Colour in the whole world',
      text: 'Mark the countries you have visited, the ones you have lived in and the ones still on your list. Every country is there, and so are the UK’s four nations, regions such as Hawaii, Bali and Tasmania, Antarctica and the North and South Poles. Open any country and it has a map of its own, with its states or provinces to colour in, pins of your own and little 3D models of its famous landmarks.',
    },
    {
      id: 'photos',
      title: 'Your photos, where they were taken',
      text: 'Each photo lands in the country it was taken in, using the location your phone saved with it. Open a country and its photos are there, sorted by trip, by date or by your own tags, ready to play as a slideshow. Already keep your travel photos in folders? Scan a folder to colour in the countries it finds, or bring your trips across from Polarsteps.',
    },
    {
      id: 'passport',
      title: 'A passport that fills itself',
      text: `Every map comes with its own passport, with everyone on the map in the one book. Each country you visit gets a page and an entry stamp, and every landmark you photograph or tick off adds a stamp of its own. There are ${count(ABOUT_NUMBERS.landmarks)} landmarks to collect, including all ${count(ABOUT_NUMBERS.heritageSites)} UNESCO World Heritage Sites, with bronze, silver and gold medals for collecting a country’s set.`,
    },
    {
      id: 'trips',
      title: 'Trips, past and planned',
      text: 'Add the trips you have taken, with their stops, dates, photos and the people who went. Plan the next one and it shows on your map, with a countdown to the day you leave. Scan a boarding pass to fill in your flight log, and tie red string from country to country in the order you travelled.',
    },
    {
      id: 'life',
      title: 'A whole life, not only holidays',
      text: 'Mark where you were born and where you have lived, and add the moments that matter: a move abroad, a wedding, a baby’s first trip. A timeline keeps them in order with your trips, and an “On this day” email, which you can turn off, brings back a photo from the same day in an earlier year.',
    },
    {
      id: 'collect',
      title: 'Things to collect',
      text: `Earn badges as your map grows and set goals of your own, such as 30 countries by 2030. Tick off the world’s capital cities, keep a bucket list of things to do, and work through Life’s One Shots: ${ABOUT_NUMBERS.oneShots} things to see or do once in a lifetime, from the Big Five to the northern lights.`,
    },
    {
      id: 'keepsakes',
      title: 'Keepsakes to print and share',
      text: 'Turn your map into a poster ready to print, from A4 to your own size up to 150 cm a side, or a wallpaper for your phone or computer. Make pictures of your map, a trip or a badge to share, look back on your year in travel as it ends, save slideshows with their own link, and send a postcard from any place you have been.',
    },
    {
      id: 'share',
      title: 'Share it, or keep it to yourself',
      text: 'Send your map, or just one trip, as a link anyone can open in their web browser, with no app to download and no account to make. Add people by email as viewers or editors, put your map on your own website, or keep everything private: nothing is public until you choose.',
    },
    {
      id: 'next',
      title: 'Find where to go next',
      text: 'Our country guides give the best months to visit and the customs worth knowing, and “Where to go next” sorts the places on your wish list by when they are at their best. For a minute a day, the daily landmark game shows one of the 3D models to guess.',
      links: ['guides', 'daily'],
    },
  ],
};

// Who it's for: the three kinds of map
export const aboutGroups = {
  kicker: 'Who it is for',
  title: 'One map for one traveller, two, or the whole family',
  items: [
    {
      id: 'solo',
      who: 'One traveller',
      title: 'Solo travellers',
      text: 'One map, one traveller: every country, photo and passport stamp in one place, kept just for you until you choose to share it.',
    },
    {
      id: 'couple',
      who: 'Two travellers',
      title: 'Couples',
      text: 'One shared map for the trips you take together. You each sign in with your own login, add photos from your own phone and share one passport.',
    },
    {
      id: 'family',
      who: `Up to ${ABOUT_NUMBERS.familyMax} travellers`,
      title: 'Families',
      text: `Up to ${ABOUT_NUMBERS.familyMax} people on one family map, children included. Children need no account of their own, and the badges keep count for each of you.`,
    },
  ],
};

// How it works, in four steps (#how-it-works)
export const aboutSteps = {
  title: 'How it works',
  items: [
    { id: 'start', title: 'Start free', text: 'Sign up, choose a map for one, two or the whole family, and give it a name.' },
    { id: 'colour', title: 'Colour it in', text: 'Tick off the countries you have been to, or scan a folder of photos and let them show you.' },
    { id: 'photos', title: 'Add your photos', text: 'They land in the right countries, and we suggest the landmarks in them for your passport.' },
    { id: 'share', title: 'Share it, or keep it', text: 'Send a link to the people you choose, or keep it all to yourself.' },
  ],
};

// The privacy promise
export const aboutPrivacy = {
  kicker: 'Your data',
  title: 'Private until you share it',
  intro: 'Sharing works like a shared document: you decide who sees what, and you can change your mind at any time.',
  points: [
    'Your map, trips and photos are private by default.',
    'No followers, no public profiles and no feed: nobody comes across your map unless you send it to them.',
    'Add people by email as viewers or editors, or turn on a link anyone can open in their browser, with no app and no account.',
    'Share one trip without sharing your whole map.',
    'Reset a link and every old copy of it stops working.',
    'The location saved inside your photos is removed from the copies other people see.',
  ],
};

// Who runs it (the SEO playbook's C7: who is behind the site): a name only, never where it is
// or what kind of business (17 Dec 2026, the user's wish). The stage name, GUIDE_AUTHOR, not the
// real one the legal pages give (26 Dec 2026, the user's choice)
export const aboutWhoRuns = {
  kicker: 'Who we are',
  title: 'Who runs it',
  paragraphs: [
    `${CompanyName} is built and run by ${GUIDE_AUTHOR}.`,
    'Questions, bug reports and ideas for the map are always welcome, through the contact page or the Feedback button on your map.',
  ],
  // Who writes the country guides, after the first paragraph (the SEO playbook's C7; the SEO review
  // of 26 Dec 2026, section 2.4): each guide's byline links here (GUIDE_AUTHOR_PAGE_URL). A simple
  // bio (the same day, the user: "just write a simple bio"): what every guide covers (each shows all
  // five parts) and how it's made, and nothing of their travels or life, which only the user knows.
  guideWriter: {
    before: `${GUIDE_AUTHOR} writes and checks the `,
    link: 'country guides',
    after: ` for ${CompanyName}: when to go, what to eat, the customs worth knowing, the places to see and the practical facts for each country. Every guide is written from scratch, not copied from other guide books or websites, and checked line by line before it's published. The day of its last check is at the top of each guide.`,
  },
};

// The banner to the plans, after who it is for (19 Dec 2026, the user's wish): the plans' names
// and the trial's days from the plans themselves
export const aboutPlans = {
  kicker: 'Plans and prices',
  title: 'Choose your travel class',
  text: `${PLANS.FREE.name} is free for as long as you like. ${PLANS.REGULAR.name} and ${PLANS.PREMIUM.name} keep your originals, make room for more photos and take the ads away, and each can be tried free for ${TRIAL_DAYS} days.`,
  link: 'Compare the plans',
};

// The closing call to action: sign up, or open your map once signed in
export const aboutCta = {
  title: 'Start your map',
  text: 'Creating a map is free. Sign up, choose solo, couple or family, and colour in your first country in under a minute.',
  signedInTitle: 'Back to your map',
  signedInText: 'Your map is a click away: add the trip you have just come home from, or plan the next one.',
};
