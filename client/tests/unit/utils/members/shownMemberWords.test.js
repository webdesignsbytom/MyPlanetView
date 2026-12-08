// What the Pricing and home pages show of what members say (src/utils/members/shownMemberWords.js):
// the real file's words, and in development, while it has nothing, the test site's samples.
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as data from '@/utils/data/membersSayData';
import * as samples from '@/dev/memberSamples';
import { countOrSample, wordsOrSamples } from '@/utils/members/shownMemberWords';

const SAMPLES = { quotes: samples.SAMPLE_QUOTES, reviews: samples.SAMPLE_REVIEWS, site: samples.SAMPLE_REVIEW_SITE };
const FILE = { quotes: data.MEMBER_QUOTES, reviews: data.MEMBER_REVIEWS, site: data.REVIEW_SITE };
const QUOTE = { words: 'Real words.', name: 'Ana', from: 'Lisbon', plan: 'REGULAR', agreed: '2027-01-20, by email' };

// The module as a page loads it, with this browser's switch as given
async function loadedWith(switchValue) {
  vi.resetModules();
  if (switchValue === null) localStorage.removeItem(samples.MEMBER_SAMPLES_KEY);
  else localStorage.setItem(samples.MEMBER_SAMPLES_KEY, switchValue);
  return import('@/utils/members/shownMemberWords');
}

afterEach(() => vi.resetModules());

describe('wordsOrSamples', () => {
  it('gives the samples only while the file has nothing at all', () => {
    expect(wordsOrSamples({ quotes: [], reviews: [], site: null }, SAMPLES)).toBe(SAMPLES);
    const real = { quotes: [QUOTE], reviews: [], site: null };
    expect(wordsOrSamples(real, SAMPLES)).toBe(real);
    const onlySite = { quotes: [], reviews: [], site: samples.SAMPLE_REVIEW_SITE };
    expect(wordsOrSamples(onlySite, SAMPLES)).toBe(onlySite);
  });
});

describe('countOrSample', () => {
  it('fills in a count the server kept back, never a real one or a failed request', () => {
    expect(countOrSample({ countriesColouredIn: null }, 48210)).toEqual({ countriesColouredIn: 48210 });
    expect(countOrSample({ countriesColouredIn: 1200 }, 48210)).toEqual({ countriesColouredIn: 1200 });
    expect(countOrSample(null, 48210)).toBeNull();
  });
});

describe('as the page loads it (development)', () => {
  it('shows the samples while the file is empty, and the count’s sample', async () => {
    const shown = await loadedWith(null);
    expect(shown.SHOWN_MEMBER_WORDS).toEqual(wordsOrSamples(FILE, SAMPLES));
    expect(shown.shownCounts({ countriesColouredIn: null })).toEqual({ countriesColouredIn: samples.SAMPLE_COLOURED_IN });
  });

  it('shows the file as it is once this browser switches them off', async () => {
    const shown = await loadedWith('off');
    expect(shown.SHOWN_MEMBER_WORDS).toEqual(FILE);
    expect(shown.shownCounts({ countriesColouredIn: null })).toEqual({ countriesColouredIn: null });
  });
});
