// The challenges advert's sample race, fields, podium and the parts it leaves out:
// src/utils/plans/houseChallenge.js
import { describe, expect, it } from 'vitest';
import { CHALLENGE_DROPS, CHALLENGE_STATUS, challengeBoard, challengeFields, challengePodium, challengeShows } from '@/utils/plans/houseChallenge';
import { CHALLENGE_LIMITS } from '@/utils/challenges/challengeRules';
import { HOUSE_CARDS } from '@/utils/plans/houseCards';
import { FILL_LAYOUTS } from '@/utils/plans/houseFit';

const SAMPLE = HOUSE_CARDS.challenges.challenge;

describe('challengeFields', () => {
  it('gives what it counts in the page’s own words, when, and the most who can be in one', () => {
    expect(challengeFields(SAMPLE)).toEqual([
      { key: 'counts', label: 'Counts', value: 'Countries been to' },
      { key: 'when', label: 'When', value: 'This year' },
      { key: 'people', label: 'People', value: `Up to ${CHALLENGE_LIMITS.members}` },
    ]);
  });
});

describe('challengeBoard', () => {
  it('ranks the sample race as the leaderboard does: places, the podium’s medals, scores and gains', () => {
    expect(challengeBoard(SAMPLE)).toEqual([
      { name: 'You', isYou: true, rank: 1, place: '1st', medal: 'gold', number: '14', words: 'countries', gain: null },
      { name: 'Your best friend', isYou: false, rank: 2, place: '2nd', medal: 'silver', number: '12', words: 'countries', gain: '2' },
      { name: 'Your sister', isYou: false, rank: 3, place: '3rd', medal: 'bronze', number: '9', words: 'countries', gain: null },
    ]);
  });

  it('gives equal scores the same place, and no medal for nought or past the podium', () => {
    const rows = challengeBoard({
      measure: 'COUNTRIES',
      board: [
        { name: 'A', count: 5 },
        { name: 'B', count: 5 },
        { name: 'C', count: 2 },
        { name: 'D', count: 1 },
        { name: 'E', count: 0 },
      ],
    });
    expect(rows.map((row) => [row.place, row.medal])).toEqual([
      ['1st', 'gold'],
      ['1st', 'gold'],
      ['3rd', 'bronze'],
      ['4th', null],
      ['5th', null],
    ]);
    expect(rows[3].words).toBe('country');
  });

  it('keeps the sample’s people clearly made up, you first, the most first', () => {
    expect(SAMPLE.board[0]).toMatchObject({ name: 'You', isYou: true });
    expect(SAMPLE.board.slice(1).every((member) => member.name.startsWith('Your '))).toBe(true);
    const counts = SAMPLE.board.map((member) => member.count);
    expect([...counts].sort((a, b) => b - a)).toEqual(counts);
  });
});

describe('CHALLENGE_DROPS and challengeShows', () => {
  it('has a list for every layout, never leaving out the hook or the button', () => {
    for (const layout of FILL_LAYOUTS) {
      expect(CHALLENGE_DROPS[layout]).toBeDefined();
      expect(CHALLENGE_DROPS[layout]).not.toContain('hook');
      expect(CHALLENGE_DROPS[layout]).not.toContain('cta');
      // What it is goes last
      expect(CHALLENGE_DROPS[layout].at(-1)).toBe('info');
    }
  });

  it('leaves the race’s third row and the gain out before the leaderboard, and the leaderboard before what it is', () => {
    const column = CHALLENGE_DROPS.column;
    expect(column.indexOf('gain')).toBeLessThan(column.indexOf('board'));
    expect(column.indexOf('third')).toBeLessThan(column.indexOf('board'));
    expect(column.indexOf('board')).toBeLessThan(column.indexOf('info'));
  });

  it('shows a part until its turn to go, and anything not on the list always', () => {
    expect(challengeShows('column', 0, 'gain')).toBe(true);
    expect(challengeShows('column', 1, 'gain')).toBe(false);
    expect(challengeShows('column', 1, 'third')).toBe(true);
    expect(challengeShows('strip', 2, 'podium')).toBe(true);
    expect(challengeShows('strip', 3, 'podium')).toBe(false);
    expect(challengeShows('slim', 9, 'hook')).toBe(true);
    expect(challengeShows('nowhere', 3, 'info')).toBe(true);
  });

  it('stamps the status a running challenge has', () => {
    expect(CHALLENGE_STATUS).toBe('On now');
  });
});

describe('challengePodium', () => {
  it('is only for a strip or a slim one', () => {
    expect(challengePodium('column', 760, 1)).toBeNull();
    expect(challengePodium('row', 560, 1)).toBeNull();
    expect(challengePodium('strip', 0, 1)).toBeNull();
  });

  it('draws the winner’s medal bigger, as the strip’s height allows, never past its own size', () => {
    const strip = challengePodium('strip', 300, 1);
    expect(strip.gold).toBe(56);
    expect(strip.other).toBeLessThan(strip.gold);
    // A shorter strip: smaller
    expect(challengePodium('strip', 220, 0.73).gold).toBeLessThan(strip.gold);
  });

  it('fills a list item’s height under the medals’ places', () => {
    const slim = challengePodium('slim', 90, 1);
    // The ticket's inside (90 less the ground's room and its edge), less the podium's room and the place's line
    expect(slim.gold).toBe(Math.min(48, Math.round(90 - 2 * 4.8 - 2 - 2 * 6.4 - 14)));
    expect(challengePodium('slim', 76, 0.62).gold).toBeLessThan(slim.gold);
    // A taller one: as big as a list photo, no bigger
    expect(challengePodium('slim', 150, 0.62).gold).toBe(48);
    // Never smaller than reads
    expect(challengePodium('slim', 40, 0.62).gold).toBe(24);
  });
});
