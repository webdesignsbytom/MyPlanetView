import { describe, expect, it } from 'vitest';
import {
  CHALLENGE_LIMITS,
  boardNews,
  challengeStatus,
  challengeWindow,
  dueToSettle,
  effectiveTarget,
  finalResultsOn,
  isOpen,
  listNews,
  parseChallengeInput,
  parseChallengeItems,
  parseProofInput,
  proofPhotoCounts,
  rankMembers,
  settlesByTarget,
  standing,
  targetMax,
  takesProofs,
  withMedals,
} from '../src/utils/challenges.js';

const day = (text) => new Date(`${text}T00:00:00.000Z`);
const PHOTO = '11111111-1111-4111-8111-111111111111';
const ITEM = '22222222-2222-4222-8222-222222222222';

describe('a challenge’s dates', () => {
  const challenge = { startsOn: day('2027-01-01'), endsOn: day('2027-01-31') };

  it('counts from the first day to the end of the last (UTC); all time has no window', () => {
    expect(challengeWindow(challenge)).toEqual({ from: day('2027-01-01'), before: day('2027-02-01') });
    expect(challengeWindow({ startsOn: null, endsOn: null })).toBeNull();
  });

  it('is upcoming, running, in its final count for 7 days, then ended', () => {
    expect(challengeStatus(challenge, new Date('2026-12-31T23:59:59Z'))).toBe('UPCOMING');
    expect(challengeStatus(challenge, new Date('2027-01-31T23:59:59Z'))).toBe('RUNNING');
    expect(challengeStatus(challenge, new Date('2027-02-01T00:00:00Z'))).toBe('FINAL_COUNT');
    expect(challengeStatus(challenge, new Date('2027-02-07T23:59:59Z'))).toBe('FINAL_COUNT');
    expect(challengeStatus(challenge, new Date('2027-02-08T00:00:00Z'))).toBe('ENDED');
    expect(finalResultsOn(challenge)).toBe('2027-02-07');
  });

  it('settles after its final count; settled is ended whatever the date', () => {
    expect(dueToSettle(challenge, new Date('2027-02-07T12:00:00Z'))).toBe(false);
    expect(dueToSettle(challenge, new Date('2027-02-08T00:00:00Z'))).toBe(true);
    expect(dueToSettle({ ...challenge, settledAt: new Date() }, new Date('2027-03-01'))).toBe(false);
    expect(challengeStatus({ ...challenge, settledAt: new Date() }, new Date('2027-01-15'))).toBe('ENDED');
  });

  it('takes people until its last day, and results through its final count', () => {
    expect(isOpen(challenge, new Date('2027-01-31T12:00:00Z'))).toBe(true);
    expect(isOpen(challenge, new Date('2027-02-02T12:00:00Z'))).toBe(false);
    expect(takesProofs(challenge, new Date('2027-02-02T12:00:00Z'))).toBe(true);
    expect(takesProofs(challenge, new Date('2026-12-02T12:00:00Z'))).toBe(false);
  });

  it('runs all time until it’s settled, never due on its own', () => {
    const allTime = { startsOn: null, endsOn: null };
    expect(challengeStatus(allTime, new Date('2040-01-01'))).toBe('RUNNING');
    expect(dueToSettle(allTime, new Date('2040-01-01'))).toBe(false);
    expect(finalResultsOn(allTime)).toBeNull();
  });
});

describe('standings', () => {
  const items = (...days) => days.map((d) => ({ at: d ? day(d) : null, amount: 1, proved: true }));

  it('knows when someone reached the target, in the order of the items’ days', () => {
    const list = items('2027-01-09', '2027-01-02', '2027-01-20');
    expect(standing(list, 2)).toEqual({ count: 3, provedCount: 3, reached: true, reachedAt: day('2027-01-09') });
    expect(standing(list, 4)).toEqual({ count: 3, provedCount: 3, reached: false, reachedAt: null });
    expect(standing(list)).toMatchObject({ count: 3, reached: false, reachedAt: null });
  });

  it('adds amounts (km, a result’s number), rounded, and counts what a photo backs apart', () => {
    const list = [
      { at: day('2027-01-02'), amount: 400.4, proved: true },
      { at: day('2027-01-05'), amount: 700.3, proved: false },
      { at: day('2027-01-07'), amount: 10, proved: true },
    ];
    expect(standing(list, 1000)).toEqual({ count: 1111, provedCount: 410, reached: true, reachedAt: day('2027-01-05') });
  });

  it('reached by an undated item: reached, with no day (the board keeps when it first saw it)', () => {
    expect(standing(items(null, null), 2)).toEqual({ count: 2, provedCount: 2, reached: true, reachedAt: null });
  });

  it('puts the first to the target first, then counts; equal places share a rank', () => {
    const ranked = rankMembers([
      { name: 'Ann', count: 6, reachedAt: day('2027-01-20') },
      { name: 'Bo', count: 5, reachedAt: day('2027-01-10') },
      { name: 'Cy', count: 4, reachedAt: null },
      { name: 'Di', count: 4, reachedAt: null },
      { name: 'Ed', count: 1, reachedAt: null },
    ]);
    expect(ranked.map((r) => [r.name, r.rank])).toEqual([['Bo', 1], ['Ann', 2], ['Cy', 3], ['Di', 3], ['Ed', 5]]);
  });

  it('gives medals to the first three, ties sharing, never for 0 or with fewer than two counting', () => {
    const board = withMedals(
      rankMembers([
        { name: 'A', count: 5, reachedAt: null, counting: true },
        { name: 'B', count: 5, reachedAt: null, counting: true },
        { name: 'C', count: 3, reachedAt: null, counting: true },
        { name: 'D', count: 0, reachedAt: null, counting: true },
      ]),
    );
    expect(board.map((r) => [r.name, r.medal])).toEqual([['A', 'GOLD'], ['B', 'GOLD'], ['C', 'BRONZE'], ['D', null]]);
    const alone = withMedals(rankMembers([{ name: 'A', count: 5, reachedAt: null, counting: true }, { name: 'B', count: 1, reachedAt: null, counting: false }]));
    expect(alone.map((r) => r.medal)).toEqual([null, null]);
  });

  it('aims at a list’s every thing when it has no target of its own', () => {
    expect(effectiveTarget({ measure: 'CHECKLIST', target: null }, 4)).toBe(4);
    expect(effectiveTarget({ measure: 'CHECKLIST', target: 2 }, 4)).toBe(2);
    expect(effectiveTarget({ measure: 'COUNTRIES', target: null }, 0)).toBeNull();
  });
});

describe('since you last looked', () => {
  const rows = [
    { userId: 'me', name: 'Me', count: 5, rank: 2, joinedAt: day('2027-01-01') },
    { userId: 'sam', name: 'Sam', count: 7, rank: 1, joinedAt: day('2027-01-01') },
    { userId: 'jo', name: 'Jo', count: 1, rank: 3, joinedAt: day('2027-01-20') },
  ];
  const seen = { userId: 'me', seenAt: day('2027-01-10'), seenRank: 1, seenCounts: { me: 4, sam: 3 } };

  it('says the rank moved, who gained, who joined and the new photos', () => {
    expect(boardNews(rows, seen, { newProofs: 2 })).toEqual({
      since: '2027-01-10T00:00:00.000Z',
      rankBefore: 1,
      rankNow: 2,
      gains: [
        { name: 'Me', isYou: true, gain: 1 },
        { name: 'Sam', isYou: false, gain: 4 },
      ],
      joined: ['Jo'],
      newProofs: 2,
    });
  });

  it('is nothing on a first look, or when nothing changed', () => {
    expect(boardNews(rows, { userId: 'me', seenAt: null })).toBeNull();
    const still = { userId: 'me', seenAt: day('2027-01-25'), seenRank: 2, seenCounts: { me: 5, sam: 7, jo: 1 } };
    expect(boardNews(rows, still)).toBeNull();
  });

  it('never marks the list for what you did yourself', () => {
    const entry = { userId: 'me', count: 7, seenAt: day('2027-01-10'), seenRank: 2, rank: 1, seenCounts: { me: 5, sam: 6 } };
    const others = [
      { userId: 'me', count: 7, joinedAt: day('2027-01-01') },
      { userId: 'sam', count: 6, joinedAt: day('2027-01-01') },
    ];
    // Your own count went up and took you past Sam: nothing from anyone else
    expect(listNews(entry, others)).toBeNull();
    expect(listNews({ ...entry, rank: 2 }, others)).toBeNull();
    // Sam's count moving is news, as is a proof of theirs
    expect(listNews(entry, [others[0], { ...others[1], count: 8 }])).toEqual({ rankBefore: 2, rankNow: 1 });
    expect(listNews(entry, others, 1)).not.toBeNull();
    // Your rank moving while your count stayed (someone left) is news
    expect(listNews({ ...entry, count: 5, seenCounts: { me: 5, sam: 6 } }, [{ ...others[0], count: 5 }, others[1]])).toEqual({ rankBefore: 2, rankNow: 1 });
  });

  it('marks the list from the kept standings', () => {
    const entry = { userId: 'me', count: 5, seenAt: day('2027-01-10'), seenRank: 1, rank: 2, seenCounts: { me: 5, sam: 7 } };
    const others = [
      { userId: 'me', count: 5, joinedAt: day('2027-01-01') },
      { userId: 'sam', count: 7, joinedAt: day('2027-01-01') },
    ];
    expect(listNews(entry, others)).toEqual({ rankBefore: 1, rankNow: 2 });
    expect(listNews({ ...entry, rank: 1 }, others)).toBeNull();
    expect(listNews({ ...entry, rank: 1 }, others, 1)).toEqual({ rankBefore: 1, rankNow: 1 });
    expect(listNews({ ...entry, rank: 1 }, [...others, { userId: 'jo', count: 0, joinedAt: day('2027-01-11') }])).not.toBeNull();
    expect(listNews({ seenAt: null }, others)).toBeNull();
  });
});

describe('a challenge’s details', () => {
  const good = { title: '  Most new  countries ', measure: 'NEW_COUNTRIES', startsOn: '2027-01-01', endsOn: '2027-12-31', target: 5 };

  it('cleans a new one', () => {
    expect(parseChallengeInput(good)).toEqual({
      ok: true,
      data: { title: 'Most new countries', measure: 'NEW_COUNTRIES', startsOn: day('2027-01-01'), endsOn: day('2027-12-31'), target: 5, photosOnly: false },
    });
    expect(parseChallengeInput({ ...good, target: null }).data.target).toBeNull();
  });

  it('refuses a bad measure, dates out of order or too long, and a bad target', () => {
    expect(parseChallengeInput({ ...good, measure: 'PHOTOS' }).ok).toBe(false);
    expect(parseChallengeInput({ ...good, endsOn: '2026-12-31' })).toEqual({ ok: false, message: 'challengeDates' });
    expect(parseChallengeInput({ ...good, endsOn: '2029-01-02' })).toEqual({ ok: false, message: 'challengeDates' });
    expect(parseChallengeInput({ ...good, startsOn: '2027-02-30' }).ok).toBe(false);
    for (const target of [0, 1.5, CHALLENGE_LIMITS.target + 1, '5']) expect(parseChallengeInput({ ...good, target }).ok, String(target)).toBe(false);
    expect(parseChallengeInput({ ...good, title: 'x'.repeat(CHALLENGE_LIMITS.title + 1) }).ok).toBe(false);
  });

  it('takes all time (no dates), never for new countries', () => {
    const allTime = parseChallengeInput({ title: 'Most landmarks', measure: 'LANDMARKS', allTime: true });
    expect(allTime).toMatchObject({ ok: true, data: { startsOn: null, endsOn: null } });
    expect(parseChallengeInput({ title: 'Most landmarks', measure: 'LANDMARKS' }).data.startsOn).toBeNull();
    expect(parseChallengeInput({ title: 'New', measure: 'NEW_COUNTRIES', allTime: true })).toEqual({ ok: false, message: 'challengeNeedsDates' });
  });

  it('holds each measure to its own target: km for distance', () => {
    expect(targetMax('DISTANCE')).toBe(1_000_000);
    expect(parseChallengeInput({ title: 'Far', measure: 'DISTANCE', allTime: true, target: 1609 }).ok).toBe(true);
    expect(parseChallengeInput({ title: 'Far', measure: 'DISTANCE', allTime: true, target: 1_000_001 })).toEqual({ ok: false, message: 'challengeTarget' });
  });

  it('takes One Shots from one list, never a list that isn’t one, nor on another measure', () => {
    expect(parseChallengeInput({ title: 'Wild', measure: 'ONE_SHOTS', allTime: true, oneShotList: 'WILDLIFE' }).data.oneShotList).toBe('WILDLIFE');
    expect(parseChallengeInput({ title: 'Wild', measure: 'ONE_SHOTS', allTime: true, oneShotList: 'BIRDS' }).ok).toBe(false);
    expect(parseChallengeInput({ title: 'Wild', measure: 'COUNTRIES', allTime: true, oneShotList: 'WILDLIFE' }).ok).toBe(false);
  });

  it('needs what an own-results challenge counts, and a list’s things', () => {
    expect(parseChallengeInput({ title: 'Dives', measure: 'OWN_RESULTS', allTime: true, resultName: ' dives ' }).data.resultName).toBe('dives');
    expect(parseChallengeInput({ title: 'Dives', measure: 'OWN_RESULTS', allTime: true })).toEqual({ ok: false, message: 'challengeResultName' });
    expect(parseChallengeInput({ title: 'Do it', measure: 'CHECKLIST', allTime: true })).toEqual({ ok: false, message: 'challengeItemsInvalid' });
    const list = parseChallengeInput({ title: 'Do it', measure: 'CHECKLIST', allTime: true, items: ['The Mongol Rally', { oneShotKey: 'skydive' }] });
    expect(list.items).toEqual([
      { title: 'The Mongol Rally', oneShotKey: null },
      { title: 'A skydive', oneShotKey: 'skydive' },
    ]);
    // A target no bigger than the list
    expect(parseChallengeInput({ title: 'Do it', measure: 'CHECKLIST', allTime: true, items: ['A', 'B'], target: 3 })).toEqual({ ok: false, message: 'challengeTarget' });
    // What people add always has a photo
    expect(parseChallengeInput({ title: 'Dives', measure: 'OWN_RESULTS', allTime: true, resultName: 'dives', photosOnly: true }).data.photosOnly).toBe(false);
  });

  it('checks a list’s things: 1 to 30, real One Shots, titles up to 80', () => {
    expect(parseChallengeItems([])).toBeNull();
    expect(parseChallengeItems(Array.from({ length: CHALLENGE_LIMITS.items + 1 }, (_, i) => `Thing ${i}`))).toBeNull();
    expect(parseChallengeItems([{ oneShotKey: 'no-such-thing' }])).toBeNull();
    expect(parseChallengeItems(['x'.repeat(CHALLENGE_LIMITS.itemTitle + 1)])).toBeNull();
  });

  it('checks only what a change sends, against the dates it keeps; the measure, dates or all time never change', () => {
    const existing = { measure: 'COUNTRIES', startsOn: day('2027-01-01'), endsOn: day('2027-01-31') };
    expect(parseChallengeInput({ endsOn: '2027-02-28' }, { existing })).toEqual({ ok: true, data: { endsOn: day('2027-02-28') } });
    expect(parseChallengeInput({ startsOn: '2027-03-01' }, { existing })).toEqual({ ok: false, message: 'challengeDates' });
    expect(parseChallengeInput({ measure: 'LANDMARKS' }, { existing })).toEqual({ ok: false, message: 'challengeMeasureFixed' });
    expect(parseChallengeInput({ allTime: true }, { existing })).toEqual({ ok: false, message: 'challengeKindFixed' });
    const allTime = { measure: 'LANDMARKS', startsOn: null, endsOn: null };
    expect(parseChallengeInput({ startsOn: '2027-01-01', endsOn: '2027-02-01' }, { existing: allTime })).toEqual({ ok: false, message: 'challengeKindFixed' });
    expect(parseChallengeInput({ photosOnly: true }, { existing: allTime })).toEqual({ ok: true, data: { photosOnly: true } });
  });

  it('keeps a list’s things once someone has ticked one', () => {
    const existing = { measure: 'CHECKLIST', startsOn: null, endsOn: null, itemCount: 2 };
    expect(parseChallengeInput({ items: ['A'] }, { existing, hasProofs: true })).toEqual({ ok: false, message: 'challengeItemsFixed' });
    expect(parseChallengeInput({ items: ['A'] }, { existing }).items).toEqual([{ title: 'A', oneShotKey: null }]);
  });
});

describe('a proof', () => {
  it('ticks a list’s thing with a photo', () => {
    expect(parseProofInput({ photoId: PHOTO, itemId: ITEM, note: ' at last ' }, 'CHECKLIST')).toEqual({
      ok: true,
      data: { photoId: PHOTO, itemId: ITEM, amount: null, note: 'at last' },
    });
    expect(parseProofInput({ photoId: PHOTO }, 'CHECKLIST').ok).toBe(false);
    expect(parseProofInput({ photoId: PHOTO, itemId: ITEM, amount: 2 }, 'CHECKLIST').ok).toBe(false);
  });

  it('adds a result, 1 when no number is given, up to 10,000', () => {
    expect(parseProofInput({ photoId: PHOTO }, 'OWN_RESULTS').data.amount).toBe(1);
    expect(parseProofInput({ photoId: PHOTO, amount: 3 }, 'OWN_RESULTS').data.amount).toBe(3);
    for (const amount of [0, 1.5, 10_001, '3']) expect(parseProofInput({ photoId: PHOTO, amount }, 'OWN_RESULTS').ok, String(amount)).toBe(false);
    expect(parseProofInput({ photoId: PHOTO, itemId: ITEM }, 'OWN_RESULTS').ok).toBe(false);
  });

  it('needs a photo, and a note of at most 200 characters; never on a map measure', () => {
    expect(parseProofInput({ amount: 1 }, 'OWN_RESULTS').ok).toBe(false);
    expect(parseProofInput({ photoId: PHOTO, note: 'x'.repeat(201) }, 'OWN_RESULTS').ok).toBe(false);
    expect(parseProofInput({ photoId: PHOTO }, 'COUNTRIES').ok).toBe(false);
  });
});

describe('an all-time challenge reaching its target (settlesByTarget)', () => {
  const allTime = { startsOn: null, endsOn: null };
  const reached = { counting: true, reachedAt: day('2020-01-01') };
  const counting = { counting: true, reachedAt: null };

  it('ends once someone reaches it and two people count', () => {
    expect(settlesByTarget(allTime, 10, [reached, counting])).toBe(true);
  });

  it('never with the starter alone, so one already past its target isn’t over as it’s made', () => {
    expect(settlesByTarget(allTime, 10, [reached])).toBe(false);
    expect(settlesByTarget(allTime, 10, [reached, { counting: false, reachedAt: null }])).toBe(false);
  });

  it('never without a target, nobody there yet, or with dates', () => {
    expect(settlesByTarget(allTime, null, [reached, counting])).toBe(false);
    expect(settlesByTarget(allTime, 10, [counting, counting])).toBe(false);
    expect(settlesByTarget({ startsOn: day('2027-01-01'), endsOn: day('2027-01-31') }, 10, [reached, counting])).toBe(false);
  });
});

describe('a proof’s photo still counting (proofPhotoCounts)', () => {
  const MAP = 'map-1';
  const photo = { mapId: MAP, kind: 'PHOTO', hidden: false, shotAt: day('2027-01-10') };
  const window = { from: day('2027-01-01'), before: day('2027-02-01') };

  it('counts a shown photo on the map that counts, in the dates', () => {
    expect(proofPhotoCounts(photo, MAP)).toBe(true);
    expect(proofPhotoCounts(photo, MAP, window)).toBe(true);
  });

  it('stops counting once hidden, on another map, a video, gone, or outside the dates', () => {
    expect(proofPhotoCounts({ ...photo, hidden: true }, MAP)).toBe(false);
    expect(proofPhotoCounts(photo, 'map-2')).toBe(false);
    expect(proofPhotoCounts(photo, null)).toBe(false);
    expect(proofPhotoCounts({ ...photo, kind: 'VIDEO' }, MAP)).toBe(false);
    expect(proofPhotoCounts(null, MAP)).toBe(false);
    expect(proofPhotoCounts({ ...photo, shotAt: day('2027-02-01') }, MAP, window)).toBe(false);
  });
});
