// What the Pricing and home pages show of what members say (docs/history/HISTORY.md job 15): the real words in
// utils/data/membersSayData.js, and in development only, while that file has nothing, the test
// site's samples (src/dev/memberSamples.js). Decided once, when the page's code loads: a build
// compiles `import.meta.env.DEV` to false, so it keeps the file's words and leaves the samples out.
import { MEMBER_QUOTES, MEMBER_REVIEWS, REVIEW_SITE } from '@/utils/data/membersSayData';
import * as samples from '@/dev/memberSamples';

/** The file's words, or the samples while the file has nothing at all (real words always win). */
export function wordsOrSamples(words, sampleWords) {
  const nothing = words.quotes.length === 0 && words.reviews.length === 0 && !words.site;
  return nothing ? sampleWords : words;
}

/** The server's answer, with the sample count where it kept its own back (null: below its minimum). */
export const countOrSample = (counts, sample) => (counts && counts.countriesColouredIn === null ? { ...counts, countriesColouredIn: sample } : counts);

const FILE_WORDS = { quotes: MEMBER_QUOTES, reviews: MEMBER_REVIEWS, site: REVIEW_SITE };

const SAMPLES_SHOWN = import.meta.env.DEV && samples.memberSamplesOn();

/** `{ quotes, reviews, site }` as the pages show them. */
export const SHOWN_MEMBER_WORDS = SAMPLES_SHOWN
  ? wordsOrSamples(FILE_WORDS, { quotes: samples.SAMPLE_QUOTES, reviews: samples.SAMPLE_REVIEWS, site: samples.SAMPLE_REVIEW_SITE })
  : FILE_WORDS;

/** The community counts as the pages show them. */
export const shownCounts = (counts) => (SAMPLES_SHOWN ? countOrSample(counts, samples.SAMPLE_COLOURED_IN) : counts);
