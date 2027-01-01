import { describe, it, expect, vi } from 'vitest';
import { videoFailureReason, warnVideoFailure } from '@/utils/photos/videoFailure';

describe('videoFailureReason', () => {
  it('says the reason given, else the video’s own error, else no picture', () => {
    expect(videoFailureReason('hls.js: networkError manifestLoadError (HTTP 403)', null)).toBe('hls.js: networkError manifestLoadError (HTTP 403)');
    // An error event (not words) with the element's MediaError: Chrome's "media error 4" had no message
    expect(videoFailureReason({ type: 'error' }, { error: { code: 4, message: '' } })).toBe('media error 4');
    expect(videoFailureReason(undefined, { error: { code: 3, message: 'PIPELINE_ERROR_DECODE' } })).toBe('media error 3 PIPELINE_ERROR_DECODE');
    expect(videoFailureReason(undefined, { error: null })).toBe('no picture');
    expect(videoFailureReason(undefined, null)).toBe('no picture');
  });

  it('warns in the console, naming where', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    warnVideoFailure('VideoPlayer', 'hls.js didn’t load', null);
    expect(warn).toHaveBeenCalledWith('[VideoPlayer] This video can’t play:', 'hls.js didn’t load');
    warn.mockRestore();
  });
});
