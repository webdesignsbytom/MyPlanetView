// The daily landmark page's own words, under the rules (the SEO review of 26 Dec 2026, section 3:
// the game draws in the browser, so the saved page had little more than its rules): what the
// landmarks are and where they come from, and the country guides to read up in. Every claim is
// checked against the game's data (tests/unit/utils/daily/dailyPageWords.test.js), and the count
// is the game's own list (DAILY_ORDER), so it grows as models join it. Never name a landmark here
// beside its country: it could be the day's answer. A website, never called an app.
import { DAILY_ORDER } from './dailyOrder';
import { CompanyName } from '@/utils/constants/constants';

const NUMBER_WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];

// The whole years the game goes before a landmark comes round again (one a day, in DAILY_ORDER)
export const DAILY_ORDER_YEARS = Math.floor(DAILY_ORDER.length / 365);

export const dailyLandmarksWords = {
  kicker: 'The landmarks',
  title: 'Where they come from',
  paragraphs: [
    `The game draws from ${DAILY_ORDER.length.toLocaleString('en-GB')} landmarks in more than 200 countries and territories, most of them UNESCO World Heritage Sites. Each day brings the next one in a fixed order, so it’s more than ${NUMBER_WORDS[DAILY_ORDER_YEARS] ?? DAILY_ORDER_YEARS} years before one comes round again.`,
    'There are castles and cathedrals, temples, mosques and monasteries, palaces, old towns and bridges, mines and canals, and the wild places too: waterfalls, mountains, islands and national parks. Some you’ll know at a glance; others are in places few people get to.',
    `Each one is a little 3D model made for ${CompanyName}. You’ll find the same models on the country maps when you start your own map, and every landmark you photograph or tick off adds a stamp to your passport.`,
  ],
  guides: 'To read up on the countries, the guides give the best months to go, what to eat, the customs worth knowing and the landmarks to see:',
  allGuides: 'All the country guides',
};
