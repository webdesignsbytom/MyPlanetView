// The daily landmark's game history: which games it lists, in what order, with what.
import { describe, expect, it } from 'vitest';
import { HISTORY_SHOWN, historyEntries } from '@/utils/daily/dailyHistory';
import { dailyModelId } from '@/utils/daily/dailyRules';

const miss = (code) => ({ code, correct: false, km: 900, direction: 'N' });
const right = (code) => ({ code, correct: true, km: 0, direction: null });
const won = (...guesses) => ({ guesses, result: 'won' });
const going = (...guesses) => ({ guesses, result: null });

describe('historyEntries', () => {
  it('lists the finished games newest first, with each one’s day, model and result', () => {
    const plays = { 1: won(miss('SE'), right('FI')), 3: { guesses: ['A', 'B', 'C', 'D', 'E', 'F'].map(() => miss('DE')), result: 'lost' } };
    const entries = historyEntries(plays, 4);
    expect(entries.map((entry) => entry.number)).toEqual([3, 1]);
    expect(entries[1]).toEqual({ number: 1, day: '2026-12-09', modelId: dailyModelId(1), guesses: plays[1].guesses, done: true, won: true });
    expect(entries[0]).toMatchObject({ number: 3, day: '2026-12-11', done: true, won: false });
  });

  it('lists an earlier day left unfinished, but today’s only once it’s over', () => {
    const plays = { 2: going(miss('SE')), 5: going(miss('NO')) };
    expect(historyEntries(plays, 5).map((entry) => [entry.number, entry.done])).toEqual([[2, false]]);
    expect(historyEntries({ ...plays, 5: won(right('FI')) }, 5).map((entry) => entry.number)).toEqual([5, 2]);
  });

  it('leaves out days with no guesses, days after today, and everything before the date is known', () => {
    const plays = { 1: { guesses: [], result: null }, 9: won(right('FI')) };
    expect(historyEntries(plays, 5)).toEqual([]);
    expect(historyEntries({ 1: won(right('FI')) }, null)).toEqual([]);
  });

  it('shows a week before “Show all”', () => {
    expect(HISTORY_SHOWN).toBe(7);
  });
});
