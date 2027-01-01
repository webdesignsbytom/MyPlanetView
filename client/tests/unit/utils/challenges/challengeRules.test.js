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
      expect(client.isOpen(challenge, now), at).toBe(server.isOpen(theirs, now));
    }
    expect(client.finalResultsOn(challenge)).toBe(server.finalResultsOn(theirs));
    expect(client.challengeStatus({ startsOn: null, endsOn: null })).toBe('RUNNING');
  });

  it('stand as the server does', () => {
    const items = [
      { at: day('2027-01-09'), amount: 1, proved: true },
      { at: day('2027-01-02'), amount: 2.4, proved: false },
      { at: null, amount: 1, proved: true },
    ];
    for (const target of [null, 2, 3, 5]) expect(client.standing(items, target)).toEqual(server.standing(items, target));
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
});

describe('a proof’s photo', () => {

  it('offers the proof picker only photos taken in the dates', () => {
    expect(client.proofPhotoDates({ startsOn: '2027-01-01', endsOn: '2027-01-31' })).toEqual({ shotFrom: '2027-01-01', shotTo: '2027-02-01' });
    expect(client.proofPhotoDates({ startsOn: null, endsOn: null })).toEqual({});
  });
});
