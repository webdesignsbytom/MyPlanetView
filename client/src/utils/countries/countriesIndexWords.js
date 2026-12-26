// The country guides' index page's own words (/travel, /countries until 26 Dec 2026; 19 Dec 2026,
// the user's wish: "match the cool new style and probably needs some more text info to help with
// seo"), and its continents' pages' (/travel/<continent>, 26 Dec 2026). Pure. Every claim
// is something each guide has (its format: utils/countries/countryContent.js; the SEO playbook's
// C8 and C10: a list page earns its place with writing of its own), and no em or en dashes.
import { CompanyName, GUIDE_AUTHOR } from '@/utils/constants/constants';
import { RATING_LABELS, RATING_MEANINGS } from './countryContent.js';
import { pluralCount } from '@/utils/functions/plural';

/** The most landmarks a guide shows (scripts/generate-country-landmarks.mjs; a test checks). */
export const GUIDE_LANDMARKS_MAX = 9;

const NUMBER_WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];
/** A count as a sentence says it: "nine", "20". */
export const countWords = (count) => NUMBER_WORDS[count] ?? count.toLocaleString('en-GB');

/** The top of the page (PageHero), its h1 the meta's page name. */
export const countriesHero = Object.freeze({
  kicker: `${CompanyName} · Country guides`,
  tagline: 'Where to go next, and when to go.',
  intro:
    'When to go, month by month, with the weather, the festivals, local customs and the practical facts for each country. Every guide is written for this site and checked by hand.',
});

/** "What a guide tells you": what every guide has, in the order a guide shows it. */
export const guideContents = Object.freeze({
  kicker: 'Inside every guide',
  title: 'What a guide tells you',
  intro:
    'Each guide is one page about one country, for deciding where to go and when. They all follow the same plan, so two countries are quick to compare.',
  items: [
    {
      id: 'when',
      title: 'When to go',
      text: 'All twelve months rated best, good or avoid, a line on each season, the weather in words, and how the regions differ where they do.',
    },
    {
      id: 'festivals',
      title: 'Festivals',
      text: 'The festivals worth planning a trip around: what they are, where they happen and when they usually fall.',
    },
    {
      id: 'culture',
      title: 'Culture and customs',
      text: 'How people greet each other, the manners that matter, tipping, what to wear, the food to try and a few phrases in the local language.',
    },
    {
      id: 'landmarks',
      title: 'Landmarks',
      text: `Up to ${countWords(GUIDE_LANDMARKS_MAX)} of the country's landmarks: the best known first, then its World Heritage Sites, each with a photo.`,
    },
    {
      id: 'facts',
      title: 'Practical facts',
      text: 'The currency, the languages, plugs and voltage, which side of the road to drive on, the time, the emergency number and the calling code.',
    },
    {
      id: 'map',
      title: 'On your map',
      text: `Mark the country as visited, lived in or somewhere to go, add your photos and plan a trip there with ${CompanyName}.`,
    },
  ],
});


/** "How to read the months": the ratings, each with its meaning (a guide's legend). */
export const monthKey = Object.freeze({
  kicker: 'Reading the months',
  title: 'Best, good or avoid',
  intro:
    'Every guide rates the twelve months for a general traveller. Below, each country shows its year in brief, a letter for each month, with its best months and the ones to avoid written out under it.',
  ratings: Object.keys(RATING_LABELS).map((rating) => ({ rating, label: RATING_LABELS[rating], meaning: RATING_MEANINGS[rating] })),
});

/** The guides of a continent, as its heading's line says it: "8 guides". */
export const guideCountWords = (count) => pluralCount(count, 'guide');

/** /travel's cards, one per continent, each opening its page (26 Dec 2026, the user's wish). */
export const continentCards = Object.freeze({
  kicker: 'Guides by continent',
  title: 'Choose a continent',
  intro: 'Pick a continent for its country guides, or find a country by name or month above.',
});

/** A continent's page's top (PageHero), its h1 the continent's name; `count` its guides. */
export const continentHero = (name, count) => ({
  kicker: `${CompanyName} · Travel guides`,
  tagline: `Where to go in ${name}, and when to go.`,
  intro: `${countWords(count).replace(/^./, (letter) => letter.toUpperCase())} country ${count === 1 ? 'guide' : 'guides'} for ${name}: when to go month by month, the weather, the festivals, local customs and the practical facts. Every guide is written for this site and checked by hand.`,
});

/** The heading over a continent's page's guides. */
export const continentListTitle = (name) => `Countries in ${name}`;

/**
 * The questions about the guides, each answered in full. `published` is how many guides are
 * published (checked); `months` whether the month pages are.
 */
export function guideQuestions({ published, months = false }) {
  const items = [
    {
      id: 'written',
      question: 'Who writes the guides?',
      // The writer named (19 Dec 2026, the user's wish), as under each guide's title
      answer: `${GUIDE_AUTHOR} writes them for ${CompanyName}, not copied from other guide books or websites, and checks each one line by line before it's published. The day of its last check is at the top of the guide.`,
    },
    {
      id: 'facts',
      question: 'Where do the practical facts come from?',
      answer:
        "From Wikidata, the free knowledge base anyone may reuse. Each guide links to its country's record there and gives the day it was read. Rules and numbers change, so check them before you travel.",
    },
    {
      id: 'landmarks',
      question: 'Which landmarks does a guide show?',
      answer: `Up to ${countWords(GUIDE_LANDMARKS_MAX)}: the country's best-known landmarks first, then its UNESCO World Heritage Sites, the earliest listed first. Each has a photo from Wikimedia Commons, with its photographer and licence named under it.`,
    },
    {
      id: 'which',
      question: "Why isn't every country here yet?",
      answer: `A guide is published only once it has been checked by hand. ${
        published === 1 ? 'One is' : `${countWords(published).replace(/^./, (letter) => letter.toUpperCase())} are`
      } published so far, and more follow as each one is checked.`,
    },
    ...(months
      ? [
          {
            id: 'months',
            question: 'Where should I go in a given month?',
            answer: 'Each month has a page of its own, listing the countries at their best then, drawn from these guides. Find them under "Month by month" above.',
          },
        ]
      : []),
    {
      id: 'free',
      question: 'Do I need an account to read them?',
      answer: 'No. The guides are free for everyone to read. An account is only for keeping a travel map of your own.',
    },
    {
      id: 'map',
      question: "Can I keep track of the countries I've been to?",
      answer: `Yes, that's what ${CompanyName} is for. Colour in every country you've been to, add your photos, collect a passport stamp for each landmark you've seen and plan the next trip. Your map is private unless you share it, and free to start.`,
    },
  ];
  return { kicker: `${items.length} questions`, title: 'Questions about the guides', items };
}

