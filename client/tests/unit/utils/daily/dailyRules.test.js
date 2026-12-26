// The daily landmark's rules (utils/daily/dailyRules.js; docs/history/HISTORY.md job 16): the day's number and
// model, the countries a guess can be, judging a guess, the squares, a day's play and the record.
import { describe, expect, it } from 'vitest';
import {
  COMPASS_POINTS,
  DAILY_COUNTRIES,
  DAILY_FIRST_DAY,
  DAILY_GUESSES,
  DAILY_HINT_AFTER,
  answerCodes,
  bearingDegrees,
  compassPoint,
  dailyModelId,
  dailyNumber,
  dailyStats,
  findCountry,
  isGuessable,
  judgeGuess,
  matchCountries,
  msUntilNextDay,
  pinPosition,
  playState,
  plainWords,
  readPlays,
  squareFor,
  squareKind,
  withGuess,
  writePlays,
} from '@/utils/daily/dailyRules';
import { DAILY_ORDER } from '@/utils/daily/dailyOrder';

const EIFFEL = { id: 'eiffel-tower', name: 'Eiffel Tower', latitude: 48.8583, longitude: 2.29448, maps: ['FR'] };
const BIG_BEN = { id: 'big-ben', name: 'Big Ben', latitude: 51.50073, longitude: -0.12462, maps: ['GB', 'XE'] };

const miss = (code, km, direction = 'N') => ({ code, correct: false, km, direction });
const right = (code) => ({ code, correct: true, km: 0, direction: null });
const won = (...misses) => ({ guesses: [...misses, right('FR')], result: 'won' });
const lost = () => ({ guesses: Array.from({ length: DAILY_GUESSES }, (_, i) => miss(['ES', 'DE', 'IT', 'PT', 'BE', 'CH'][i], 500)), result: 'lost' });

describe('the day', () => {
  it('numbers the days from the first, by the UTC date', () => {
    expect(DAILY_FIRST_DAY).toBe('2026-12-09');
    expect(dailyNumber(new Date('2026-12-09T00:00:00Z'))).toBe(1);
    expect(dailyNumber(new Date('2026-12-09T23:59:59Z'))).toBe(1);
    expect(dailyNumber(new Date('2026-12-10T00:00:00Z'))).toBe(2);
    expect(dailyNumber(Date.parse('2027-01-01T12:00:00Z'))).toBe(24);
    // Before the first day it's the first
    expect(dailyNumber(new Date('2026-11-30T12:00:00Z'))).toBe(1);
  });

  it('gives the day’s model in the fixed order, round again after the last', () => {
    expect(dailyModelId(1)).toBe(DAILY_ORDER[0]);
    expect(dailyModelId(2)).toBe(DAILY_ORDER[1]);
    expect(dailyModelId(DAILY_ORDER.length)).toBe(DAILY_ORDER.at(-1));
    expect(dailyModelId(DAILY_ORDER.length + 1)).toBe(DAILY_ORDER[0]);
    expect(dailyModelId(0)).toBe(DAILY_ORDER[0]);
  });

  it('counts the time to the next one, at UTC midnight', () => {
    expect(msUntilNextDay(new Date('2026-12-09T23:00:00Z'))).toBe(60 * 60 * 1000);
    expect(msUntilNextDay(new Date('2026-12-09T00:00:00Z'))).toBe(24 * 60 * 60 * 1000);
    expect(msUntilNextDay(Date.parse('2026-12-09T23:59:59.500Z'))).toBe(500);
  });
});

describe('a landmark’s day', () => {
  it('is the UTC day it was today’s landmark', async () => {
    const { dailyDay, dailyNumber } = await import('@/utils/daily/dailyRules');
    expect(dailyDay(1)).toBe('2026-12-09');
    expect(dailyDay(10)).toBe('2026-12-18');
    expect(dailyDay(24)).toBe('2027-01-01');
    expect(dailyNumber(new Date(`${dailyDay(57)}T23:59:59Z`))).toBe(57);
  });
});

describe('the countries a guess can be', () => {
  it('are the map’s countries A to Z, never a nation, region, Antarctica or a pole', () => {
    const names = DAILY_COUNTRIES.map((country) => country.name);
    expect(names).toEqual([...names].sort((a, b) => a.localeCompare(b, 'en')));
    expect(isGuessable('FR')).toBe(true);
    expect(isGuessable('GB')).toBe(true);
    for (const code of ['XE', 'XC', 'XB', 'XH', 'AQ', 'XN', 'XS']) expect(isGuessable(code)).toBe(false);
  });

  it('compares words without accents, capitals or marks', () => {
    expect(plainWords('  Côte d’Ivoire! ')).toBe('cote d ivoire');
    expect(plainWords(null)).toBe('');
  });

  it('finds a country named in full, or by another name', () => {
    expect(findCountry('France')).toBe('FR');
    expect(findCountry('  FRANCE ')).toBe('FR');
    expect(findCountry("Cote d'Ivoire")).toBe('CI');
    expect(findCountry('Guinea-Bissau')).toBe('GW');
    expect(findCountry('uk')).toBe('GB');
    expect(findCountry('England')).toBe('GB');
    expect(findCountry('USA')).toBe('US');
    expect(findCountry('Holland')).toBe('NL');
    expect(findCountry('Fra')).toBeNull();
    expect(findCountry('')).toBeNull();
    expect(findCountry('Atlantis')).toBeNull();
  });

  it('offers the names that start with what’s typed first, then a word, then the rest', () => {
    expect(matchCountries('fra')[0]).toBe('FR');
    expect(matchCountries('guinea').slice(0, 2)).toEqual(['GN', 'GW']);
    expect(matchCountries('guinea')).toEqual(expect.arrayContaining(['GQ', 'PG']));
    expect(matchCountries('united')).toEqual(expect.arrayContaining(['GB', 'US', 'AE']));
    expect(matchCountries('uk')[0]).toBe('GB');
    expect(matchCountries('')).toEqual([]);
  });

  it('never offers a country already guessed, and eight at most', () => {
    expect(matchCountries('fra', ['FR'])).not.toContain('FR');
    expect(matchCountries('a').length).toBe(8);
    expect(matchCountries('a', [], 3).length).toBe(3);
    expect(new Set(matchCountries('an')).size).toBe(matchCountries('an').length);
  });
});

describe('judging a guess', () => {
  it('takes any country whose map draws the model, a UK nation’s as the UK', () => {
    expect(answerCodes(EIFFEL)).toEqual(['FR']);
    expect(answerCodes(BIG_BEN)).toEqual(['GB']);
    expect(answerCodes({ maps: ['XC', 'GB'] })).toEqual(['GB']);
    expect(judgeGuess('FR', EIFFEL)).toEqual({ code: 'FR', correct: true, km: 0, direction: null });
    expect(judgeGuess('GB', BIG_BEN).correct).toBe(true);
  });

  it('says how far a miss is from the landmark, and which way', () => {
    const spain = judgeGuess('ES', EIFFEL);
    expect(spain.correct).toBe(false);
    expect(spain.km).toBeGreaterThan(700);
    expect(spain.km).toBeLessThan(1300);
    expect(['N', 'NE']).toContain(spain.direction);
    const germany = judgeGuess('DE', EIFFEL);
    expect(['W', 'SW']).toContain(germany.direction);
    const australia = judgeGuess('AU', EIFFEL);
    expect(australia.km).toBeGreaterThan(14000);
  });

  it('places a country at its pin', () => {
    const france = pinPosition('FR');
    expect(france.latitude).toBeGreaterThan(44);
    expect(france.latitude).toBeLessThan(49);
    expect(france.longitude).toBeGreaterThan(0);
    expect(france.longitude).toBeLessThan(5);
    expect(pinPosition('ZZ')).toBeNull();
  });

  it('turns a bearing into the nearest of eight compass points', () => {
    expect(COMPASS_POINTS).toEqual(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']);
    expect(compassPoint(0)).toBe('N');
    expect(compassPoint(22)).toBe('N');
    expect(compassPoint(23)).toBe('NE');
    expect(compassPoint(180)).toBe('S');
    expect(compassPoint(350)).toBe('N');
    expect(compassPoint(-90)).toBe('W');
    expect(Math.round(bearingDegrees({ latitude: 0, longitude: 0 }, { latitude: 10, longitude: 0 }))).toBe(0);
    expect(Math.round(bearingDegrees({ latitude: 0, longitude: 0 }, { latitude: 0, longitude: 10 }))).toBe(90);
    expect(Math.round(bearingDegrees({ latitude: 0, longitude: 10 }, { latitude: 0, longitude: 0 }))).toBe(270);
  });

  it('gives each guess its square', () => {
    expect(squareFor(right('FR'))).toBe('🟩');
    expect(squareFor(miss('ES', 999))).toBe('🟨');
    expect(squareFor(miss('ES', 1000))).toBe('🟧');
    expect(squareFor(miss('ES', 2999))).toBe('🟧');
    expect(squareFor(miss('ES', 3000))).toBe('🟥');
    expect(squareFor(miss('ES', null))).toBe('🟥');
    // The kinds the game history's drawn squares are coloured by, the same bands
    expect([right('FR'), miss('ES', 999), miss('ES', 1000), miss('ES', 2999), miss('ES', 3000), miss('ES', null)].map(squareKind)).toEqual([
      'right',
      'close',
      'near',
      'near',
      'far',
      'far',
    ]);
  });
});

describe('a day’s play', () => {
  it('starts with every guess left and no hint', () => {
    expect(playState(undefined)).toEqual({ guesses: [], done: false, won: false, hint: false, left: DAILY_GUESSES });
  });

  it('shows the name as a hint after three misses', () => {
    expect(DAILY_HINT_AFTER).toBe(3);
    let play;
    play = withGuess(play, miss('ES', 1000));
    play = withGuess(play, miss('DE', 800));
    expect(playState(play).hint).toBe(false);
    play = withGuess(play, miss('IT', 1100));
    expect(playState(play)).toMatchObject({ hint: true, done: false, left: 3 });
  });

  it('ends when a guess is right, or with the sixth', () => {
    expect(withGuess({ guesses: [miss('ES', 1000)], result: null }, right('FR'))).toEqual({ guesses: [miss('ES', 1000), right('FR')], result: 'won' });
    let play;
    for (const code of ['ES', 'DE', 'IT', 'PT', 'BE']) play = withGuess(play, miss(code, 500));
    expect(play.result).toBeNull();
    play = withGuess(play, miss('CH', 500));
    expect(play.result).toBe('lost');
    expect(playState(play)).toMatchObject({ done: true, won: false, hint: true, left: 0 });
    expect(playState(won())).toMatchObject({ done: true, won: true, hint: true });
  });

  it('notes when the last guess was made, given the time', () => {
    const at = Date.parse('2026-12-20T23:30:00Z');
    expect(withGuess(null, miss('ES', 1000), at)).toEqual({ guesses: [miss('ES', 1000)], result: null, playedAt: at });
    expect(withGuess({ guesses: [miss('ES', 1000)], result: null, playedAt: 1 }, right('FR'), at + 60000).playedAt).toBe(at + 60000);
    expect(withGuess(null, miss('ES', 1000))).not.toHaveProperty('playedAt');
  });
});

describe('the plays kept in this browser', () => {
  it('keeps when a game was played, and drops a time that isn’t one', () => {
    const text = JSON.stringify({ days: { 4: { guesses: [right('FR')], playedAt: 1766272200000 }, 5: { guesses: [right('FR')], playedAt: 'today' }, 6: { guesses: [right('FR')], playedAt: -3 } } });
    const plays = readPlays(text);
    expect(plays[4]).toEqual({ guesses: [right('FR')], result: 'won', playedAt: 1766272200000 });
    expect(plays[5]).not.toHaveProperty('playedAt');
    expect(plays[6]).not.toHaveProperty('playedAt');
  });

  it('reads back what was written', () => {
    const plays = { 1: won(miss('ES', 1000, 'NE')), 2: lost() };
    expect(readPlays(writePlays(plays))).toEqual(plays);
  });

  it('drops anything that isn’t a play, and settles each day’s result from its guesses', () => {
    expect(readPlays(null)).toEqual({});
    expect(readPlays('not json')).toEqual({});
    expect(readPlays('[1,2]')).toEqual({});
    const text = JSON.stringify({
      days: {
        0: { guesses: [right('FR')] },
        x: { guesses: [right('FR')] },
        3: { guesses: 'no' },
        4: { guesses: [{ code: 'fr', correct: true }, miss('ES', -5, 'UP'), right('FR'), miss('DE', 400)], result: 'lost' },
        5: { guesses: [miss('ES', 1234.4, 'NE')], result: 'won' },
      },
    });
    expect(readPlays(text)).toEqual({
      4: { guesses: [{ code: 'ES', correct: false, km: null, direction: null }, right('FR')], result: 'won' },
      5: { guesses: [miss('ES', 1234, 'NE')], result: null },
    });
  });
});

describe('the record', () => {
  it('counts the days played and won, the run of days won and the best', () => {
    const plays = { 1: won(), 2: won(), 3: lost(), 4: won(), 5: won(), 6: { guesses: [miss('ES', 100)], result: null } };
    expect(dailyStats(plays, 5)).toEqual({ played: 5, won: 4, streak: 2, best: 2 });
  });

  it('keeps yesterday’s run until today’s is finished, and loses it after a day missed', () => {
    const plays = { 1: won(), 2: won(), 3: won() };
    expect(dailyStats(plays, 4)).toEqual({ played: 3, won: 3, streak: 3, best: 3 });
    expect(dailyStats({ ...plays, 4: { guesses: [miss('ES', 100)], result: null } }, 4).streak).toBe(3);
    expect(dailyStats({ ...plays, 4: lost() }, 4).streak).toBe(0);
    expect(dailyStats(plays, 5).streak).toBe(0);
    expect(dailyStats(plays, 5).best).toBe(3);
  });

  it('never counts a day after today', () => {
    expect(dailyStats({ 9: won() }, 5)).toEqual({ played: 0, won: 0, streak: 0, best: 0 });
    expect(dailyStats({}, 1)).toEqual({ played: 0, won: 0, streak: 0, best: 0 });
  });
});
