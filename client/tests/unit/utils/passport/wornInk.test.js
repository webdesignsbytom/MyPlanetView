import { describe, expect, it } from 'vitest';
import { WORN_SEEDS, wornHash, wornSeed } from '@/utils/passport/wornInk';

describe('wornInk', () => {
  it('gives each stamp a wear of the few, the same every time', () => {
    expect(wornHash('PARIS')).toBe(wornHash('PARIS'));
    expect(wornHash('PARIS')).not.toBe(wornHash('NICE'));
    expect(Number.isInteger(wornHash('東京'))).toBe(true);
    expect(wornHash('東京')).toBeGreaterThanOrEqual(0);
    const seeds = ['PARIS', 'NICE', 'ROME', 'TOKYO', 'CAIRO', 'SYDNEY', 'LUANDA', 'KOTOR'].map(wornSeed);
    for (const seed of seeds) expect(WORN_SEEDS).toContain(seed);
    expect(new Set(seeds).size).toBeGreaterThan(2);
  });
});
