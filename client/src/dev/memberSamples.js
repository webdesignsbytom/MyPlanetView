// Sample members' words for the test site (the user, 9 Dec 2026: "just add some samples data for
// this test site"): made-up quotes, reviews, a review site's rating and a count, so the Pricing
// and home pages can be seen with what members say on them (docs/history/HISTORY.md job 15; docs/API.md
// "Community counts").
//
// Development only (`npm run dev`, `npm run dev:mock`), and only while
// utils/data/membersSayData.js has nothing in it: utils/members/shownMemberWords.js picks them up
// behind `import.meta.env.DEV`, which a build compiles to false, so none of this ships (CI looks
// for MEMBER_SAMPLES_KEY in dist/). Never copy these into the real file: what's there must be
// real members' own words, with their yes.
//
// localStorage['mpv:memberSamples'] = 'off' (then a reload) shows the pages as they are with
// nothing yet; the e2e tests start with it off (fixtures.js `memberSamples`), and so do the unit
// tests (tests/unit/setup.js).

export const MEMBER_SAMPLES_KEY = 'mpv:memberSamples';

const SAMPLE = '2026-12-09, a sample for the test site';

export const SAMPLE_QUOTES = [
  {
    words: 'I finally have every trip in one place, and the passport makes me smile every time I open it.',
    name: 'Hannah',
    from: 'Leeds',
    plan: 'PREMIUM',
    agreed: SAMPLE,
  },
  { words: 'My kids love the passport. We fill it in after every holiday.', name: 'Ana', from: 'Lisbon', plan: 'REGULAR', agreed: SAMPLE, home: true },
  {
    words: 'Twenty years of travel, finally on one map. The strings between the countries are my favourite thing.',
    name: 'Priya',
    from: 'Toronto',
    plan: 'PREMIUM',
    agreed: SAMPLE,
  },
  {
    words: 'I used to keep a spreadsheet of where I’d been. This is so much nicer, and it was free to start.',
    name: 'Marco',
    from: 'Melbourne',
    plan: 'FREE',
    agreed: SAMPLE,
  },
  {
    words: 'We made a couple’s map on our honeymoon and haven’t stopped. Fourteen countries so far.',
    name: 'Lena',
    from: 'Berlin',
    plan: 'REGULAR',
    agreed: SAMPLE,
  },
  {
    words: 'The poster of our map is framed in the hall. Everyone who visits finds their own country on it.',
    name: 'Tunde',
    from: 'Lagos',
    plan: 'PREMIUM',
    agreed: SAMPLE,
  },
];

export const SAMPLE_REVIEWS = [
  {
    rating: 5,
    words: 'Beautiful site. I coloured in thirty countries in one evening, and the passport stamps are a joy.',
    name: 'Jo',
    date: '2026-11-28',
    site: 'Trustpilot',
    url: 'https://example.com/reviews/sample-1',
  },
  {
    rating: 4,
    words: 'Great for remembering where we went. I’d love even more map styles, but the World map is lovely.',
    name: 'Lee',
    date: '2026-12-02',
    site: 'Trustpilot',
    url: 'https://example.com/reviews/sample-2',
  },
  {
    rating: 5,
    words: 'Imported all our Polarsteps trips in minutes. The badges have my kids planning the next holiday already.',
    name: 'Kim',
    date: '2026-12-05',
    site: 'Trustpilot',
    url: 'https://example.com/reviews/sample-3',
  },
];

export const SAMPLE_REVIEW_SITE = { name: 'Trustpilot', url: 'https://example.com/review/my-planet-view', rating: 4.8, count: 126, checked: '2026-12-01' };

// Shown when the server keeps its count back (below its minimum, as a local database is)
export const SAMPLE_COLOURED_IN = 48210;

/** Whether this browser shows the samples: yes, unless switched off (and never without storage). */
export function memberSamplesOn() {
  try {
    return localStorage.getItem(MEMBER_SAMPLES_KEY) !== 'off';
  } catch {
    return false;
  }
}
