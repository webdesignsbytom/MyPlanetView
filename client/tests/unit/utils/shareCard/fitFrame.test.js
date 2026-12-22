import { describe, expect, it } from 'vitest';
import { fitFrame } from '@/utils/shareCard/fitFrame';

describe('fitFrame', () => {
  it('a tall shape in a tall room takes its whole height', () => {
    expect(fitFrame({ width: 288, height: 400 }, 9 / 16)).toEqual({ width: 225, height: 400 });
  });

  it('a shape too wide for the room takes its whole width', () => {
    expect(fitFrame({ width: 288, height: 600 }, 4 / 5)).toEqual({ width: 288, height: 360 });
  });

  it('a room with no size yet gives nothing', () => {
    expect(fitFrame({ width: 0, height: 400 }, 4 / 5)).toBeNull();
    expect(fitFrame({ width: 288, height: 0 }, 4 / 5)).toBeNull();
  });
});
