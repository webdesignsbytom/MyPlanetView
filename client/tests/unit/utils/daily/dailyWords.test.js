// The daily landmark's words (utils/daily/dailyWords.js): distances, a guess said, the result to
// paste into chats (never the answer) and the countdown.
import { describe, expect, it } from 'vitest';
import {
  DAILY_URL,
  DIRECTION_ARROWS,
  DIRECTION_WORDS,
  countdownClock,
  countdownWords,
  distanceWords,
  guessSentence,
  guessesLeftWords,
  resultText,
  resultTitle,
  scoreStampFoot,
  scoreWords,
  squareKey,
} from '@/utils/daily/dailyWords';
import { COMPASS_POINTS } from '@/utils/daily/dailyRules';
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';

const miss = (code, km, direction) => ({ code, correct: false, km, direction });
const right = (code) => ({ code, correct: true, km: 0, direction: null });

describe('a guess in words', () => {
  it('has words and an arrow for every compass point', () => {
    for (const point of COMPASS_POINTS) {
      expect(DIRECTION_WORDS[point]).toBeTruthy();
      expect(DIRECTION_ARROWS[point]).toBeTruthy();
    }
  });

  it('says a distance in the viewer’s unit alone, never both', () => {
    expect(distanceWords(640)).toBe('640 km');
    expect(distanceWords(12345, 'km')).toBe('12,345 km');
    expect(distanceWords(640, 'miles')).toBe('398 miles');
    expect(distanceWords(12345, 'miles')).toBe('7,671 miles');
    expect(distanceWords(1, 'miles')).toBe('1 mile');
  });

  it('says what a guess found', () => {
    expect(guessSentence(right('FR'))).toBe('France: right!');
    expect(guessSentence(miss('ES', 640, 'NE'))).toBe('Spain: 640 km away, to the north-east.');
    expect(guessSentence(miss('ES', 640, 'NE'), 'miles')).toBe('Spain: 398 miles away, to the north-east.');
    expect(guessSentence(miss('ES', 640, null))).toBe('Spain: 640 km away.');
    expect(guessSentence(miss('ES', null, null))).toBe('Spain: not it.');
  });

  it('keys the squares in the viewer’s unit', () => {
    expect(squareKey()).toEqual([
      ['🟩', 'Right'],
      ['🟨', 'Under 1,000 km away'],
      ['🟧', 'Under 3,000 km away'],
      ['🟥', 'Further'],
    ]);
    expect(squareKey('miles').map(([, words]) => words)).toEqual(['Right', 'Under 621 miles away', 'Under 1,864 miles away', 'Further']);
  });

  it('says the guesses left', () => {
    expect(guessesLeftWords(6)).toBe('6 guesses left');
    expect(guessesLeftWords(1)).toBe('1 guess left');
  });
});

describe('the result to share', () => {
  it('scores a day found or not', () => {
    expect(scoreWords([miss('ES', 1, 'N'), right('FR')], true)).toBe('2/6');
    expect(scoreWords([miss('ES', 1, 'N')], false)).toBe('X/6');
  });

  it('says on the score stamp how the day went', () => {
    expect(scoreStampFoot([right('FR')], true)).toBe('FOUND FIRST TIME');
    expect(scoreStampFoot([miss('ES', 1, 'N'), right('FR')], true)).toBe('FOUND IN 2 GUESSES');
    expect(scoreStampFoot([miss('ES', 1, 'N')], false)).toBe('TRY AGAIN TOMORROW');
  });

  it('gives the squares and arrows, and the page’s address, never the answer', () => {
    // The page's own address, never its old one (/daily, which redirects)
    expect(DAILY_URL).toBe(`${FULL_BUSINESS_URL}/daily-landmark-game`);
    const text = resultText({ number: 12, guesses: [miss('DE', 4000, 'W'), miss('ES', 1500, 'NE'), right('FR')], won: true });
    expect(text).toBe(['Daily landmark, 20 Dec 2026: 3/6', '🟥⬅️ 🟧↗️ 🟩', DAILY_URL].join('\n'));
    expect(text).not.toMatch(/France|Spain|Germany/);
  });

  it('titles a result by its day, never a number', () => {
    expect(resultTitle(1)).toBe('Daily landmark, 9 Dec 2026');
    expect(resultTitle(24)).toBe('Daily landmark, 1 Jan 2027');
    expect(resultText({ number: 12, guesses: [right('FR')], won: true })).not.toContain('#');
  });

  it('says the closest miss on a day not found, and leaves the address out when asked', () => {
    const guesses = [miss('DE', 4000, 'W'), miss('ES', 640, 'NE'), miss('IT', 900, 'NW'), miss('PT', 1500, 'NE'), miss('BE', 260, 'S'), miss('CH', 480, 'NW')];
    expect(resultText({ number: 3, guesses, won: false }, { url: null })).toBe(
      ['Daily landmark, 11 Dec 2026: X/6', '🟥⬅️ 🟨↗️ 🟨↖️ 🟧↗️ 🟨⬇️ 🟨↖️', 'Closest: 260 km away'].join('\n'),
    );
    expect(resultText({ number: 3, guesses, won: false }, { url: null, unit: 'miles' })).toContain('Closest: 162 miles away');
  });
});

describe('the countdown', () => {
  it('is a clock', () => {
    expect(countdownClock((4 * 3600 + 12 * 60 + 9) * 1000)).toBe('04:12:09');
    expect(countdownClock(500)).toBe('00:00:01');
    expect(countdownClock(-5)).toBe('00:00:00');
  });

  it('and words for screen readers', () => {
    expect(countdownWords((4 * 3600 + 12 * 60 + 9) * 1000)).toBe('4 hours and 12 minutes');
    expect(countdownWords(3600 * 1000)).toBe('1 hour');
    expect(countdownWords(61 * 1000)).toBe('1 minute');
    expect(countdownWords(30 * 1000)).toBe('under a minute');
  });
});

describe('the game history’s words', () => {
  const miss = (code, direction) => ({ code, correct: false, km: 900, direction });
  const right = (code) => ({ code, correct: true, km: 0, direction: null });

  it('gives a square per guess and a miss’s arrow, as the shared result does', async () => {
    const { resultMarks } = await import('@/utils/daily/dailyWords');
    expect(resultMarks([miss('ES', 'W'), miss('DE', null), right('FR')])).toBe('🟨⬅️ 🟨 🟩');
    expect(resultMarks([])).toBe('');
  });

  it('names a past landmark’s day, and how its game ended', async () => {
    const { historyDayWords, historyResultWords, historyStampWords, historyGuessesWords, gamesWords } = await import('@/utils/daily/dailyWords');
    expect(historyDayWords('2026-12-18')).toBe('Fri 18 Dec 2026');
    const wonIn2 = { guesses: [miss('ES', 'N'), right('FR')], done: true, won: true };
    const lost = { guesses: Array(6).fill(miss('ES', 'N')), done: true, won: false };
    const left = { guesses: [miss('ES', 'N')], done: false, won: false };
    expect([wonIn2, lost, left].map(historyStampWords)).toEqual(['Won', 'Lost', 'Unfinished']);
    expect([wonIn2, lost, left].map(historyGuessesWords)).toEqual(['2 of 6', '6 of 6', '1 of 6']);
    expect(historyResultWords(wonIn2)).toBe('Won in 2 of 6 guesses');
    expect(historyResultWords({ guesses: [right('FR')], done: true, won: true })).toBe('Won in 1 of 6 guesses');
    expect(historyResultWords(lost)).toBe('Lost: not found in 6 guesses');
    expect(historyResultWords(left)).toBe('Not finished: 1 of 6 guesses');
    expect([gamesWords(1), gamesWords(12)]).toEqual(['1 game', '12 games']);
  });

  it('says when a game was played: the day of its last guess, else the landmark’s day', async () => {
    const { playedDayWords } = await import('@/utils/daily/dailyWords');
    // Noon UTC is the same day in nearly every time zone
    expect(playedDayWords({ day: '2026-12-19', playedAt: Date.parse('2026-12-20T12:00:00Z') })).toBe('Sun 20 Dec 2026');
    expect(playedDayWords({ day: '2026-12-19', playedAt: null })).toBe('Sat 19 Dec 2026');
  });

  it('says each guess in words, and what each kind of square means, in the viewer’s unit', async () => {
    const { historyGuessWords, squareKindKey } = await import('@/utils/daily/dailyWords');
    expect(historyGuessWords({ code: 'ES', correct: false, km: 640, direction: 'NE' }, 0)).toBe('Guess 1, Spain: 640 km away, to the north-east.');
    expect(historyGuessWords(right('FR'), 2)).toBe('Guess 3, France: right!');
    expect(squareKindKey()).toEqual([
      { kind: 'right', words: 'Right country' },
      { kind: 'close', words: 'Under 1,000 km away' },
      { kind: 'near', words: 'Under 3,000 km away' },
      { kind: 'far', words: '3,000 km or more away' },
    ]);
    expect(squareKindKey('miles').map(({ words }) => words)).toEqual(['Right country', 'Under 621 miles away', 'Under 1,864 miles away', '1,864 miles or more away']);
  });
});
