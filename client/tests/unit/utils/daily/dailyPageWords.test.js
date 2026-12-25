// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { DAILY_ORDER } from '@/utils/daily/dailyOrder';
import { answerCodes } from '@/utils/daily/dailyRules';
import { DAILY_ORDER_YEARS, dailyLandmarksWords } from '@/utils/daily/dailyPageWords';
import { LANDMARK_MODELS } from '@/utils/map/landmarkModels';
import { LANDMARKS } from '@/dev/mock/data/landmarks';

// The daily landmark page's own words (the SEO review of 26 Dec 2026, section 3): every claim
// checked against the game's own landmarks, the models in DAILY_ORDER
const BY_ID = new Map(LANDMARK_MODELS.map((model) => [model.id, model]));
const GAME = DAILY_ORDER.map((id) => BY_ID.get(id));
const NAMES = GAME.map((model) => model.name);
const words = dailyLandmarksWords;
const allWords = [words.kicker, words.title, ...words.paragraphs, words.guides, words.allGuides];
const NUMBER_WORDS = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];

// Each kind of place the words name, and how the models' names show it
const KINDS = {
  castles: /castle/i,
  cathedrals: /cathedral/i,
  temples: /temple/i,
  mosques: /mosque/i,
  monasteries: /monastery/i,
  palaces: /palace/i,
  'old towns': /old town|historic cent(re|er)|old city|medina/i,
  bridges: /bridge/i,
  mines: /\bmine\b|mining|saltpeter/i,
  canals: /canal/i,
  waterfalls: /\bfalls\b|waterfall/i,
  mountains: /\bmount\b|mountain/i,
  islands: /island/i,
  'national parks': /national park/i,
};

describe('the daily landmark page’s own words', () => {
  it('counts the game’s own landmarks, and the years before one comes round again', () => {
    expect(GAME.every(Boolean)).toBe(true);
    expect(words.paragraphs[0]).toContain(`draws from ${DAILY_ORDER.length.toLocaleString('en-GB')} landmarks`);
    const years = words.paragraphs[0].match(/more than (\w+) years before one comes round again/)[1];
    expect(NUMBER_WORDS.indexOf(years) + 1).toBe(DAILY_ORDER_YEARS);
    expect(DAILY_ORDER.length).toBeGreaterThan(DAILY_ORDER_YEARS * 365);
  });

  it('says where they come from and how many are World Heritage Sites as the data has them', () => {
    expect(words.paragraphs[0]).toContain('in more than 200 countries and territories, most of them UNESCO World Heritage Sites');
    expect(new Set(GAME.flatMap(answerCodes)).size).toBeGreaterThan(200);
    const heritage = new Set(LANDMARKS.filter((landmark) => landmark.isUnesco).map((landmark) => landmark.wikidataId));
    expect(GAME.filter((model) => heritage.has(model.landmark)).length).toBeGreaterThan(GAME.length / 2);
  });

  it('names only kinds of places the game has, at least two of each', () => {
    for (const [kind, pattern] of Object.entries(KINDS)) {
      expect(words.paragraphs[1], kind).toContain(kind);
      expect(NAMES.filter((name) => pattern.test(name)).length, kind).toBeGreaterThanOrEqual(2);
    }
  });

  // A landmark beside its country could be the day's answer
  it('never names one of the game’s landmarks', () => {
    const text = allWords.join(' ');
    expect(NAMES.filter((name) => text.includes(name))).toEqual([]);
  });

  it('keeps the site’s copy rules: never an app, no long dashes', () => {
    for (const text of allWords) {
      for (const match of text.matchAll(/\bapps?\b/gi)) expect(text.slice(Math.max(0, match.index - 3), match.index), text).toBe('no ');
      expect(text, text).not.toMatch(/[–—]/);
    }
  });
});
