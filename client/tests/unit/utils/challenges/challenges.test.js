import { describe, expect, it } from 'vitest';
import {
  CHALLENGE_MAX_DAYS,
  CHALLENGE_TARGET_MAX,
  CHALLENGE_TITLE_MAX,
  challengeBodyFrom,
  challengeFormFrom,
  emptyChallengeForm,
} from '@/utils/challenges/challengeForm';
import {
  CHALLENGE_KINDS,
  CHALLENGE_MEASURES,
  CHALLENGE_MEASURE_ORDER,
  CHALLENGE_QUESTIONS,
  STATUS_WORDS,
  challengeName,
  countParts,
  countWords,
  dateRange,
  kindOf,
  listNewsWords,
  mapNoteWords,
  measureDescription,
  measureLabel,
  newsLines,
  ordinal,
  podiumMedal,
  resultWords,
  targetWords,
  unprovedWords,
} from '@/utils/challenges/challengeWords';
// The server's rules: the client copies them
import { CHALLENGE_LIMITS, CHALLENGE_MEASURES as SERVER_MEASURES } from '../../../../../server/src/utils/challenges.js';

const form = (extra = {}) => ({
  ...emptyChallengeForm('2027-06-01'),
  title: 'Most new countries',
  measure: 'NEW_COUNTRIES',
  mapId: 'map-1',
  ...extra,
});

describe('the challenge rules', () => {
  it('match the server’s', () => {
    // What a challenge may count, and words for every measure
    expect([...CHALLENGE_MEASURE_ORDER].sort()).toEqual([...SERVER_MEASURES].sort());
    expect(Object.keys(CHALLENGE_MEASURES).sort()).toEqual([...SERVER_MEASURES].sort());
    expect(CHALLENGE_TITLE_MAX).toBe(CHALLENGE_LIMITS.title);
    expect(CHALLENGE_TARGET_MAX).toBe(CHALLENGE_LIMITS.target);
    expect(CHALLENGE_MAX_DAYS).toBe(CHALLENGE_LIMITS.days);
  });

  it('words every measure, with dates and all time', () => {
    for (const measure of CHALLENGE_MEASURE_ORDER) {
      expect(Object.keys(CHALLENGE_MEASURES[measure]).sort()).toEqual(['allTime', 'description', 'label', 'many', 'one']);
    }
  });

  it('has three kinds, each measure in one', () => {
    expect(CHALLENGE_KINDS.map((k) => k.id)).toEqual(['MAP', 'OWN_RESULTS', 'CHECKLIST']);
    expect(kindOf('LANDMARKS')).toBe('MAP');
    expect(kindOf('OWN_RESULTS')).toBe('OWN_RESULTS');
    expect(kindOf('CHECKLIST')).toBe('CHECKLIST');
  });
});

describe('emptyChallengeForm and challengeFormFrom', () => {
  it('starts a new challenge on this calendar year, countries been to, from the maps', () => {
    expect(emptyChallengeForm('2026-11-23')).toMatchObject({
      title: '',
      kind: 'MAP',
      measure: 'COUNTRIES',
      when: 'dates',
      startsOn: '2026-01-01',
      endsOn: '2026-12-31',
      target: '',
      photosOnly: false,
      mapId: '',
    });
  });

  it('fills the form from a challenge, its target as text, a distance in the viewer’s unit', () => {
    const challenge = { title: 'Race', measure: 'LANDMARKS', startsOn: '2026-03-01', endsOn: '2026-06-30', target: 12, allTime: false };
    expect(challengeFormFrom(challenge)).toMatchObject({ title: 'Race', kind: 'MAP', measure: 'LANDMARKS', when: 'dates', target: '12' });
    expect(challengeFormFrom({ ...challenge, target: null }).target).toBe('');
    expect(challengeFormFrom({ title: 'Far', measure: 'DISTANCE', allTime: true, target: 1609 }, { unit: 'miles' })).toMatchObject({ when: 'allTime', target: '1000' });
    const list = challengeFormFrom({ title: 'Do it', measure: 'CHECKLIST', allTime: true, items: [{ title: 'Zip', oneShotKey: null }] });
    expect(list).toMatchObject({ kind: 'CHECKLIST', things: [{ title: 'Zip', oneShotKey: '' }] });
  });
});

describe('challengeBodyFrom', () => {
  it('makes a new challenge’s body, the title tidied and no target as null', () => {
    expect(challengeBodyFrom(form({ title: '  Most   new\tcountries ' }))).toEqual({
      ok: true,
      body: { title: 'Most new countries', startsOn: '2027-01-01', endsOn: '2027-12-31', target: null, photosOnly: false, measure: 'NEW_COUNTRIES', mapId: 'map-1' },
    });
    expect(challengeBodyFrom(form({ target: ' 25 ' })).body.target).toBe(25);
  });

  it('sends all time with no dates, never for new countries', () => {
    expect(challengeBodyFrom(form({ measure: 'LANDMARKS', when: 'allTime' })).body).toMatchObject({ allTime: true, measure: 'LANDMARKS' });
    expect(challengeBodyFrom(form({ measure: 'LANDMARKS', when: 'allTime' })).body).not.toHaveProperty('startsOn');
    expect(challengeBodyFrom(form({ when: 'allTime' })).errors.when).toBe('New countries need a first and last day.');
  });

  it('sends a distance in km, typed in miles', () => {
    expect(challengeBodyFrom(form({ measure: 'DISTANCE', target: '1000' }), { unit: 'miles' }).body.target).toBe(1609);
    expect(challengeBodyFrom(form({ measure: 'DISTANCE', target: '1000' }), { unit: 'km' }).body.target).toBe(1000);
  });

  it('needs what an own-results challenge counts, and a list’s things', () => {
    const own = challengeBodyFrom(form({ kind: 'OWN_RESULTS', resultName: ' dives ' }));
    expect(own.body).toMatchObject({ measure: 'OWN_RESULTS', resultName: 'dives' });
    expect(own.body).not.toHaveProperty('photosOnly');
    expect(challengeBodyFrom(form({ kind: 'OWN_RESULTS', resultName: '' })).errors.resultName).toBeTruthy();
    const list = challengeBodyFrom(form({ kind: 'CHECKLIST', things: [{ title: ' The Mongol Rally ', oneShotKey: '' }, { title: '', oneShotKey: 'skydive' }, { title: '', oneShotKey: '' }] }));
    expect(list.body.items).toEqual([
      { title: 'The Mongol Rally', oneShotKey: null },
      { title: '', oneShotKey: 'skydive' },
    ]);
    expect(challengeBodyFrom(form({ kind: 'CHECKLIST', things: [] })).errors.things).toBe('Add at least one thing to do.');
    expect(challengeBodyFrom(form({ kind: 'CHECKLIST', things: [{ title: 'A', oneShotKey: '' }], target: '2' })).errors.target).toMatch(/list’s 1 things/);
  });

  it('sends One Shots from one list', () => {
    expect(challengeBodyFrom(form({ measure: 'ONE_SHOTS', oneShotList: 'WILDLIFE' })).body.oneShotList).toBe('WILDLIFE');
    expect(challengeBodyFrom(form({ measure: 'ONE_SHOTS', oneShotList: '' })).body).not.toHaveProperty('oneShotList');
  });

  it('says what is wrong with each field', () => {
    const result = challengeBodyFrom({ ...form(), title: '  ', measure: 'STEPS', startsOn: '2027-02-30', endsOn: 'soon', target: 'ten', mapId: '' });
    expect(result).toEqual({
      ok: false,
      errors: {
        title: 'Give it a title.',
        measure: 'Choose what it counts.',
        startsOn: 'Choose the first day.',
        endsOn: 'Choose the last day.',
        target: 'A whole number, or empty.',
        mapId: 'Choose the map that counts for you.',
      },
    });
  });

  it('wants the last day on or after the first, and at most two years on', () => {
    expect(challengeBodyFrom(form({ endsOn: '2027-01-01' })).ok).toBe(true);
    expect(challengeBodyFrom(form({ endsOn: '2026-12-31' })).errors.endsOn).toBe('The last day comes after the first.');
    expect(challengeBodyFrom(form({ endsOn: '2028-12-31' })).ok).toBe(true);
    expect(challengeBodyFrom(form({ endsOn: '2029-01-01' })).errors.endsOn).toBe('A challenge can last up to two years.');
  });

  it('takes targets from 1 to each measure’s most, whole numbers only', () => {
    for (const target of ['0', '-1', '1.5', String(CHALLENGE_TARGET_MAX + 1), '1e2x']) {
      expect(challengeBodyFrom(form({ target })).ok, target).toBe(false);
    }
    expect(challengeBodyFrom(form({ target: '1' })).ok).toBe(true);
    expect(challengeBodyFrom(form({ measure: 'LANDMARKS', target: '1500' })).ok).toBe(true);
  });

  it('sends only what changed for a change, never the measure, the dates’ kind or a map', () => {
    const existing = { title: 'Most new countries', measure: 'NEW_COUNTRIES', startsOn: '2027-01-01', endsOn: '2027-12-31', target: null, allTime: false, photosOnly: false };
    expect(challengeBodyFrom(form({ mapId: '' }), { existing })).toEqual({ ok: true, body: {} });
    expect(challengeBodyFrom(form({ mapId: '', target: '5', endsOn: '2027-06-30', measure: 'nonsense', photosOnly: true }), { existing })).toEqual({
      ok: true,
      body: { endsOn: '2027-06-30', target: 5, photosOnly: true },
    });
    const allTime = { title: 'Ever', measure: 'LANDMARKS', startsOn: null, endsOn: null, target: null, allTime: true, photosOnly: false };
    expect(challengeBodyFrom({ ...form(), title: 'Ever again', mapId: '' }, { existing: allTime }).body).toEqual({ title: 'Ever again' });
  });

  it('sends a list’s things only when they changed, and never once they’re locked', () => {
    const existing = { title: 'Do it', measure: 'CHECKLIST', allTime: true, target: null, aim: 1, items: [{ title: 'Zip', oneShotKey: null }] };
    const same = { ...form({ title: 'Do it', kind: 'CHECKLIST', mapId: '' }), things: [{ title: 'Zip', oneShotKey: '' }] };
    expect(challengeBodyFrom(same, { existing }).body).toEqual({});
    const more = { ...same, things: [...same.things, { title: 'Dive', oneShotKey: '' }] };
    expect(challengeBodyFrom(more, { existing }).body.items).toHaveLength(2);
    expect(challengeBodyFrom(more, { existing, thingsChangeable: false }).body).toEqual({});
  });
});

describe('the challenge words', () => {
  it('labels a measure, a list of One Shots and own results, or gives it back', () => {
    expect(measureLabel('LANDMARKS')).toBe('Landmarks');
    expect(measureLabel('STEPS')).toBe('STEPS');
    expect(measureLabel({ measure: 'ONE_SHOTS', oneShotList: 'WILDLIFE' })).toBe('Life’s One Shots: Wildlife');
    expect(measureLabel({ measure: 'OWN_RESULTS', resultName: 'dives' })).toBe('Your own results: dives');
  });

  it('describes what counts with dates or all time, and whether only photos count', () => {
    expect(measureDescription({ measure: 'LANDMARKS', allTime: true })).toMatch(/^Every landmark/);
    expect(measureDescription({ measure: 'LANDMARKS', allTime: false, photosOnly: true })).toMatch(/Only what has a photo counts\.$/);
  });

  it('counts in the measure’s words, distance in the viewer’s unit, results in their own name', () => {
    expect(countWords('NEW_COUNTRIES', 3)).toBe('3 new countries');
    expect(countWords('LANDMARKS', 1)).toBe('1 landmark');
    expect(countWords('COUNTRIES', 1200)).toBe('1,200 countries');
    expect(countWords('STEPS', 4)).toBe('4');
    expect(countWords('DISTANCE', 1609, { unit: 'miles' })).toBe('1,000 miles');
    expect(countWords('DISTANCE', 1609)).toBe('1,609 km');
    expect(countWords({ measure: 'OWN_RESULTS', resultName: 'dives' }, 4)).toBe('4 dives');
  });

  it('gives a count’s number and words apart, for the leaderboard', () => {
    expect(countParts('NEW_COUNTRIES', 1)).toEqual({ number: '1', words: 'new country' });
    expect(countParts('COUNTRIES', 1200)).toEqual({ number: '1,200', words: 'countries' });
    expect(countParts('STEPS', 4)).toEqual({ number: '4', words: '' });
  });

  it('words a target: first to a number, a distance, or a list’s every thing', () => {
    expect(targetWords({ measure: 'COUNTRIES', target: 5 })).toBe('First to 5');
    expect(targetWords({ measure: 'DISTANCE', target: 1609 }, { unit: 'miles' })).toBe('First to 1,000 miles');
    expect(targetWords({ measure: 'CHECKLIST', target: null, aim: 3 })).toBe('All 3 things');
    expect(targetWords({ measure: 'COUNTRIES', target: null })).toBeNull();
  });

  // 19 Dec 2026, the user's wish: "a slightly different one for 1st, 2nd and 3rd"
  it('gives the podium its medals, shared by equal places, never for nought; once settled, the server’s', () => {
    expect([1, 2, 3, 4].map((rank) => podiumMedal({ rank, count: 5 }))).toEqual(['gold', 'silver', 'bronze', null]);
    expect(podiumMedal({ rank: 1, count: 0 })).toBe(null);
    expect([1, 1, 3].map((rank) => podiumMedal({ rank, count: 2 }))).toEqual(['gold', 'gold', 'bronze']);
    expect(podiumMedal({ rank: 1, count: 5, medal: null }, { settled: true })).toBe(null);
    expect(podiumMedal({ rank: 2, count: 5, medal: 'SILVER' }, { settled: true })).toBe('silver');
  });

  it('words where a challenge stands, its dates or all time', () => {
    expect(STATUS_WORDS).toEqual({ UPCOMING: 'Starts soon', RUNNING: 'On now', FINAL_COUNT: 'Final count', ENDED: 'Finished' });
    expect(dateRange({ startsOn: '2027-01-01', endsOn: '2027-12-31' })).toBe('1 Jan 2027 to 31 Dec 2027');
    expect(dateRange({ startsOn: null, endsOn: null, allTime: true })).toBe('All time');
  });

  it('says what changed since you last looked', () => {
    const news = { since: '2027-01-10T00:00:00.000Z', rankBefore: 3, rankNow: 2, gains: [{ name: 'Sam', isYou: false, gain: 2 }, { name: 'Me', isYou: true, gain: 1 }], joined: ['Jo'], newProofs: 3 };
    expect(newsLines(news, { measure: 'LANDMARKS' })).toEqual(['You moved up to 2nd', 'Sam: +2 landmarks', 'You: +1 landmark', 'Jo joined', '3 new photos']);
    expect(newsLines(null, { measure: 'LANDMARKS' })).toEqual([]);
    expect(listNewsWords({ rankBefore: 3, rankNow: 2 })).toBe('You’re up to 2nd');
    expect(listNewsWords({ rankBefore: 1, rankNow: 2 })).toBe('You’re down to 2nd');
    expect(listNewsWords({ rankBefore: 1, rankNow: 1 })).toBe('New results');
    expect(mapNoteWords({ title: 'most countries', myRank: 2 })).toBe('You’re 2nd in Most countries');
  });

  it('asks for photos, and words a result', () => {
    expect(unprovedWords({ measure: 'LANDMARKS' }, 3)).toBe('3 of your landmarks have no photo yet');
    expect(unprovedWords({ measure: 'LANDMARKS' }, 1)).toBe('1 of your landmarks has no photo yet');
    expect(resultWords({ medal: 'GOLD', rank: 1, memberCount: 4 })).toBe('You won!');
    expect(resultWords({ medal: null, rank: 4, memberCount: 6 })).toBe('4th of 6');
  });

  it('answers how challenges work, each question its own `faq-` id', () => {
    expect(CHALLENGE_QUESTIONS.length).toBeGreaterThanOrEqual(10);
    for (const q of CHALLENGE_QUESTIONS) {
      expect(q.id).toMatch(/^faq-challenges-/);
      expect(q.answer.length).toBeGreaterThan(40);
    }
    expect(new Set(CHALLENGE_QUESTIONS.map((q) => q.id)).size).toBe(CHALLENGE_QUESTIONS.length);
  });

  it('writes ordinals, the teens included', () => {
    expect([1, 2, 3, 4, 11, 12, 13, 21, 22, 23, 101, 111, 112].map(ordinal)).toEqual([
      '1st', '2nd', '3rd', '4th', '11th', '12th', '13th', '21st', '22nd', '23rd', '101st', '111th', '112th',
    ]);
  });

  // 19 Dec 2026, the user's wish: "always capitalise the first letter of the name"
  it('shows a title with its first letter a capital, the rest as typed', () => {
    expect(challengeName('sdacs')).toBe('Sdacs');
    expect(challengeName('summer of LANDMARKS')).toBe('Summer of LANDMARKS');
    expect(challengeName('été en Europe')).toBe('Été en Europe');
    expect(challengeName('')).toBe('');
    expect(challengeName(undefined)).toBe('');
  });
});
