import { describe, expect, it } from 'vitest';
import { inTransferGrace } from '@/utils/map/mapGrace';

const NOW = new Date('2027-01-02T12:00:00.000Z').getTime();
const DAY = 24 * 60 * 60 * 1000;
const at = (days) => new Date(NOW + days * DAY).toISOString();

describe('inTransferGrace', () => {
  it('is true for a map handed over while its grace date is ahead', () => {
    expect(inTransferGrace({ isDefault: false, graceUntil: at(60) }, NOW)).toBe(true);
  });

  it('is false once the date has passed, or with none', () => {
    expect(inTransferGrace({ isDefault: false, graceUntil: at(-1) }, NOW)).toBe(false);
    expect(inTransferGrace({ isDefault: false, graceUntil: null }, NOW)).toBe(false);
    expect(inTransferGrace({}, NOW)).toBe(false);
    expect(inTransferGrace(null, NOW)).toBe(false);
  });

  // The browser test run's finding 42 (2 Jan 2027): made the main map, its page still said it
  // would need paying for
  it('is never true for the main map, which is always on the plan', () => {
    expect(inTransferGrace({ isDefault: true, graceUntil: at(60) }, NOW)).toBe(false);
  });

  // Findings 41 and 42: a map on its owner's plan anyway (handed back to an owner with room, or a
  // slot freed since) comes from the server with no date, whatever the map keeps
  it('is false for a map the server sends with no grace date', () => {
    expect(inTransferGrace({ isDefault: false, tier: 'PLAN', locked: false, graceUntil: null }, NOW)).toBe(false);
  });

  it('reads the clock when no time is given', () => {
    expect(inTransferGrace({ graceUntil: new Date(Date.now() + DAY).toISOString() })).toBe(true);
  });
});
