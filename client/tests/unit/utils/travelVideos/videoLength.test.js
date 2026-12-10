import { afterEach, describe, expect, it } from 'vitest';
import { VIDEO_SECONDS_KEY, askedSeconds } from '@/utils/travelVideos/videoLength';

afterEach(() => window.localStorage.removeItem(VIDEO_SECONDS_KEY));

describe('askedSeconds (the end-to-end tests’ short videos)', () => {
  it('reads the length the tests asked for', () => {
    expect(VIDEO_SECONDS_KEY).toBe('mpv:videoSeconds');
    window.localStorage.setItem(VIDEO_SECONDS_KEY, '3');
    expect(askedSeconds()).toBe(3);
  });

  it('asks for nothing when unset or out of range', () => {
    expect(askedSeconds()).toBeUndefined();
    for (const value of ['0', '-2', '61', 'soon']) {
      window.localStorage.setItem(VIDEO_SECONDS_KEY, value);
      expect(askedSeconds()).toBeUndefined();
    }
  });
});
