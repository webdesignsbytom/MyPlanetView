// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  GUIDE_LANDMARKS_MAX,
  countWords,
  countriesHero,
  guideContents,
  guideCountWords,
  guideQuestions,
  monthKey,
} from '@/utils/countries/countriesIndexWords';
import { FACT_FIELDS, RATINGS, RATING_MEANINGS } from '@/utils/countries/countryContent';
import { COUNTRY_LANDMARKS } from '@/content/countries/landmarks.generated';

// Every string the index says of its own
const allWords = () => {
  const questions = guideQuestions({ published: 20, months: true });
  return [
    ...Object.values(countriesHero),
    guideContents.kicker,
    guideContents.title,
    guideContents.intro,
    ...guideContents.items.flatMap((item) => [item.title, item.text]),
    monthKey.kicker,
    monthKey.title,
    monthKey.intro,
    questions.title,
    ...questions.items.flatMap((item) => [item.question, item.answer]),
  ];
};

describe('the guides’ index words', () => {
  // The SEO playbook's C8: what the index says a guide has, a guide has
  it('says as many landmarks as a guide shows at most', () => {
    const most = Math.max(...Object.values(COUNTRY_LANDMARKS).map((list) => list.length));
    expect(GUIDE_LANDMARKS_MAX).toBe(most);
    expect(guideContents.items.find((item) => item.id === 'landmarks').text).toContain('Up to nine');
  });

  it('names every practical fact a guide gives, in its order', () => {
    // "facts" reads: the currency, the languages, plugs and voltage, driving, the time, the
    // emergency number and the calling code
    expect(FACT_FIELDS.map((field) => field.key)).toEqual(['currency', 'languages', 'plugs', 'driving', 'timeZones', 'emergency', 'callingCode']);
    const text = guideContents.items.find((item) => item.id === 'facts').text;
    ['currency', 'languages', 'plugs and voltage', 'drive', 'time', 'emergency number', 'calling code'].forEach((words) => expect(text).toContain(words));
  });

  it('lists the six parts of a guide, each with its own id', () => {
    expect(guideContents.items.map((item) => item.id)).toEqual(['when', 'festivals', 'culture', 'landmarks', 'facts', 'map']);
  });

  it('keys the ratings in a guide’s order with a guide’s own meanings', () => {
    expect(monthKey.ratings.map((row) => row.rating)).toEqual(RATINGS);
    monthKey.ratings.forEach((row) => expect(row.meaning).toBe(RATING_MEANINGS[row.rating]));
    expect(monthKey.ratings.map((row) => row.label)).toEqual(['Best', 'Good', 'Avoid']);
  });

  // 19 Dec 2026, the user's wish: "i write the guides so add my name"
  it('names who writes the guides, as each guide does', () => {
    const written = guideQuestions({ published: 20 }).items.find((item) => item.id === 'written').answer;
    expect(written.startsWith('Tom Harrison writes them for My Planet View')).toBe(true);
  });

  it('says how many are published, in words', () => {
    const which = (published) => guideQuestions({ published }).items.find((item) => item.id === 'which').answer;
    expect(which(20)).toContain('20 are published so far');
    expect(which(9)).toContain('Nine are published so far');
    expect(which(1)).toContain('One is published so far');
  });

  it('asks about the month pages only when there are some, and counts its questions', () => {
    const without = guideQuestions({ published: 20 });
    const withMonths = guideQuestions({ published: 20, months: true });
    expect(without.items.map((item) => item.id)).not.toContain('months');
    expect(withMonths.items.map((item) => item.id)).toContain('months');
    expect(withMonths.kicker).toBe(`${withMonths.items.length} questions`);
    expect(new Set(withMonths.items.map((item) => item.id)).size).toBe(withMonths.items.length);
  });

  it('counts a continent’s guides', () => {
    expect(guideCountWords(1)).toBe('1 guide');
    expect(guideCountWords(58)).toBe('58 guides');
    expect(countWords(9)).toBe('nine');
    expect(countWords(20)).toBe('20');
  });

  it('never calls the site an app, and has no em or en dashes', () => {
    allWords().forEach((words) => {
      expect(words).not.toMatch(/\bapp\b/i);
      expect(words).not.toMatch(/[–—]/);
    });
  });
});
