// The client's copy of the friends challenges' rules (docs/history/HISTORY.md job 23), compared with the
// server's: the same answers for the same inputs, the client's days as "YYYY-MM-DD".
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/challenges/challengeRules';
import * as server from '../../../../../server/src/utils/challenges.js';

const day = (text) => new Date(`${text}T00:00:00.000Z`);
// The server's answer with its days as the client's strings
const asClient = (answer) => {
  if (!answer.ok) return answer;
  const data = { ...answer.data };
  for (const field of ['startsOn', 'endsOn']) if (data[field] instanceof Date) data[field] = data[field].toISOString().slice(0, 10);
  return answer.items ? { ...answer, data } : { ok: true, data };
};

describe('the rules', () => {
  it('have the server’s measures, limits and targets', () => {
    expect(client.CHALLENGE_MEASURES).toEqual([...server.CHALLENGE_MEASURES]);
    expect(client.MAP_MEASURES).toEqual([...server.MAP_MEASURES]);
    expect(client.PROOF_MEASURES).toEqual([...server.PROOF_MEASURES]);
    expect(client.CHALLENGE_LIMITS).toEqual({ ...server.CHALLENGE_LIMITS });
    expect(client.FINAL_COUNT_DAYS).toBe(server.FINAL_COUNT_DAYS);
    for (const measure of client.CHALLENGE_MEASURES) expect(client.targetMax(measure)).toBe(server.targetMax(measure));
  });

  it('stand where the server says, on every day around the end', () => {
    const challenge = { startsOn: '2027-01-01', endsOn: '2027-01-31' };
    const theirs = { startsOn: day('2027-01-01'), endsOn: day('2027-01-31') };
    for (const at of ['2026-12-31T23:59:59Z', '2027-01-15T00:00:00Z', '2027-02-01T00:00:00Z', '2027-02-07T23:59:59Z', '2027-02-08T00:00:00Z']) {
      const now = new Date(at);
      expect(client.challengeStatus(challenge, now), at).toBe(server.challengeStatus(theirs, now));
      expect(client.dueToSettle(challenge, now), at).toBe(server.dueToSettle(theirs, now));
      expect(client.isOpen(challenge, now), at).toBe(server.isOpen(theirs, now));
      expect(client.takesProofs(challenge, now), at).toBe(server.takesProofs(theirs, now));
    }
    expect(client.finalResultsOn(challenge)).toBe(server.finalResultsOn(theirs));
    expect(client.challengeStatus({ startsOn: null, endsOn: null })).toBe('RUNNING');
  });

  it('stand, rank and give medals as the server does', () => {
    const items = [
      { at: day('2027-01-09'), amount: 1, proved: true },
      { at: day('2027-01-02'), amount: 2.4, proved: false },
      { at: null, amount: 1, proved: true },
    ];
    for (const target of [null, 2, 3, 5]) expect(client.standing(items, target)).toEqual(server.standing(items, target));
    const rows = [
      { userId: 'a', count: 3, reachedAt: null, counting: true },
      { userId: 'b', count: 5, reachedAt: day('2027-05-01'), counting: true },
      { userId: 'c', count: 3, reachedAt: null, counting: true },
      { userId: 'd', count: 0, reachedAt: null, counting: false },
    ];
    expect(client.withMedals(client.rankMembers(rows))).toEqual(server.withMedals(server.rankMembers(rows)));
  });

  it('say what changed since you last looked as the server does', () => {
    const rows = [
      { userId: 'me', name: 'Me', count: 5, rank: 2, joinedAt: day('2027-01-01') },
      { userId: 'sam', name: 'Sam', count: 7, rank: 1, joinedAt: day('2027-01-01') },
      { userId: 'jo', name: 'Jo', count: 1, rank: 3, joinedAt: day('2027-01-20') },
    ];
    const seen = { userId: 'me', seenAt: day('2027-01-10'), seenRank: 1, seenCounts: { me: 4, sam: 3 } };
    expect(client.boardNews(rows, seen, { newProofs: 2 })).toEqual(server.boardNews(rows, seen, { newProofs: 2 }));
    const entry = { seenAt: day('2027-01-10'), seenRank: 1, rank: 2, seenCounts: { me: 5 } };
    const others = [{ userId: 'me', count: 5, joinedAt: day('2027-01-01') }];
    expect(client.listNews(entry, others)).toEqual(server.listNews(entry, others));
    // Your own gain, and the rank it took you to, are no news on either side
    const mine = { userId: 'me', count: 7, seenAt: day('2027-01-10'), seenRank: 2, rank: 1, seenCounts: { me: 5, sam: 6 } };
    const board = [
      { userId: 'me', count: 7, joinedAt: day('2027-01-01') },
      { userId: 'sam', count: 6, joinedAt: day('2027-01-01') },
    ];
    expect(client.listNews(mine, board)).toBeNull();
    expect(client.listNews(mine, board)).toEqual(server.listNews(mine, board));
    const samMoved = [board[0], { ...board[1], count: 8 }];
    expect(client.listNews(mine, samMoved)).toEqual(server.listNews(mine, samMoved));
  });

  it('read a challenge’s details as the server does', () => {
    const bodies = [
      { title: ' Most  countries ', measure: 'COUNTRIES', startsOn: '2027-01-01', endsOn: '2027-12-31', target: 5 },
      { title: 'Ever', measure: 'LANDMARKS', allTime: true },
      { title: 'New', measure: 'NEW_COUNTRIES', allTime: true },
      { title: 'Far', measure: 'DISTANCE', allTime: true, target: 1609 },
      { title: 'Far', measure: 'DISTANCE', allTime: true, target: 1_000_001 },
      { title: 'Wild', measure: 'ONE_SHOTS', allTime: true, oneShotList: 'WILDLIFE' },
      { title: 'Wild', measure: 'ONE_SHOTS', allTime: true, oneShotList: 'BIRDS' },
      { title: 'Dives', measure: 'OWN_RESULTS', allTime: true, resultName: ' dives ' },
      { title: 'Dives', measure: 'OWN_RESULTS', allTime: true },
      { title: 'List', measure: 'CHECKLIST', allTime: true, items: ['The Mongol Rally', { oneShotKey: 'skydive' }] },
      { title: 'List', measure: 'CHECKLIST', allTime: true, items: ['A'], target: 2 },
      { title: 'List', measure: 'CHECKLIST', allTime: true },
      { title: 'Bad', measure: 'TRIPS', allTime: true },
      { title: 'Bad dates', measure: 'COUNTRIES', startsOn: '2027-02-30', endsOn: '2027-12-31' },
      { title: 'Too long', measure: 'COUNTRIES', startsOn: '2027-01-01', endsOn: '2029-01-02' },
    ];
    for (const body of bodies) expect(client.parseChallengeInput(body), JSON.stringify(body)).toEqual(asClient(server.parseChallengeInput(body)));

    const existing = { measure: 'COUNTRIES', startsOn: '2027-01-01', endsOn: '2027-01-31' };
    const theirs = { measure: 'COUNTRIES', startsOn: day('2027-01-01'), endsOn: day('2027-01-31') };
    for (const change of [{ endsOn: '2027-02-28' }, { startsOn: '2027-03-01' }, { allTime: true }, { measure: 'LANDMARKS' }, { photosOnly: true }]) {
      expect(client.parseChallengeInput(change, { existing }), JSON.stringify(change)).toEqual(asClient(server.parseChallengeInput(change, { existing: theirs })));
    }
  });

  it('read a proof as the server does', () => {
    const photoId = '11111111-1111-4111-8111-111111111111';
    const itemId = '22222222-2222-4222-8222-222222222222';
    const cases = [
      [{ photoId, itemId }, 'CHECKLIST'],
      [{ photoId }, 'CHECKLIST'],
      [{ photoId, amount: 3, note: ' deep ' }, 'OWN_RESULTS'],
      [{ photoId, amount: 0 }, 'OWN_RESULTS'],
      [{ photoId }, 'COUNTRIES'],
    ];
    for (const [body, measure] of cases) expect(client.parseProofInput(body, measure)).toEqual(server.parseProofInput(body, measure));
  });
});

describe('ending by a target, and a proof’s photo (the server’s answers)', () => {
  const allTime = { startsOn: null, endsOn: null };
  const reached = { counting: true, reachedAt: day('2020-01-01') };
  const counting = { counting: true, reachedAt: null };

  it('ends an all-time challenge at its target only once two count', () => {
    for (const [challenge, target, rows] of [
      [allTime, 10, [reached, counting]],
      [allTime, 10, [reached]],
      [allTime, 10, [reached, { counting: false, reachedAt: null }]],
      [allTime, null, [reached, counting]],
      [{ startsOn: '2027-01-01', endsOn: '2027-01-31' }, 10, [reached, counting]],
    ]) {
      const theirs = challenge.startsOn ? { startsOn: day(challenge.startsOn), endsOn: day(challenge.endsOn) } : challenge;
      expect(client.settlesByTarget(challenge, target, rows)).toBe(server.settlesByTarget(theirs, target, rows));
    }
    expect(client.settlesByTarget(allTime, 10, [reached])).toBe(false);
  });

  it('counts a proof’s photo as the server does', () => {
    const photo = { mapId: 'm', kind: 'PHOTO', hidden: false, shotAt: day('2027-01-10') };
    const window = { from: day('2027-01-01'), before: day('2027-02-01') };
    for (const [p, mapId, w] of [
      [photo, 'm', null],
      [photo, 'm', window],
      [{ ...photo, hidden: true }, 'm', null],
      [{ ...photo, kind: 'VIDEO' }, 'm', null],
      [photo, 'other', null],
      [null, 'm', null],
      [{ ...photo, shotAt: day('2026-12-31') }, 'm', window],
    ]) {
      expect(client.proofPhotoCounts(p, mapId, w)).toBe(server.proofPhotoCounts(p, mapId, w));
    }
  });

  it('offers the proof picker only photos taken in the dates', () => {
    expect(client.proofPhotoDates({ startsOn: '2027-01-01', endsOn: '2027-01-31' })).toEqual({ shotFrom: '2027-01-01', shotTo: '2027-02-01' });
    expect(client.proofPhotoDates({ startsOn: null, endsOn: null })).toEqual({});
  });
});
