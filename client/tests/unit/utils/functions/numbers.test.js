import { describe, expect, it } from 'vitest';

import * as server from '../../../../../server/src/utils/numbers.js';
import { clamp } from '@/utils/functions/numbers';

describe('clamp', () => {
  it('keeps a number between two others', () => {
    expect(clamp(5, 0, 10)).toBe(5);
    expect(clamp(-3, 0, 10)).toBe(0);
    expect(clamp(12, 0, 10)).toBe(10);
    expect(clamp(0.5, 0, 1)).toBe(0.5);
    expect(clamp(-2, -1, 1)).toBe(-1);
  });

  it('gives the upper one when the two cross, as the copies it replaced did', () => {
    expect(clamp(5, 10, 3)).toBe(3);
  });

  it('matches the server’s copy', () => {
    for (const [value, min, max] of [[5, 0, 10], [-3, 0, 10], [12, 0, 10], [5, 10, 3]]) {
      expect(server.clamp(value, min, max)).toBe(clamp(value, min, max));
    }
  });
});
