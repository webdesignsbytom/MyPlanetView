// 2 Jan 2027, the browser test run's finding 50: a failed video said "Mux POST /video/v1/uploads
// failed (400)" in the upload box
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { PHOTO_UPLOAD_FAILED, VIDEO_UPLOAD_FAILED, uploadFailureMessage } from '@/utils/photos/uploadFailure';
import { UncheckableVideoError } from '@/utils/photos/videoFile';

let warn;
beforeEach(() => {
  warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
});
afterEach(() => warn.mockRestore());

describe('uploadFailureMessage', () => {
  it('gives the server’s words, or the API client’s own', () => {
    const refused = Object.assign(new Error('Request failed with status code 502'), {
      friendlyMessage: 'That video couldn’t be uploaded. Please try again later.',
    });
    expect(uploadFailureMessage(refused, { video: true })).toBe('That video couldn’t be uploaded. Please try again later.');
    expect(uploadFailureMessage({ friendlyMessage: 'That file is too large.' })).toBe('That file is too large.');
    expect(warn).not.toHaveBeenCalled();
  });

  it('gives the upload’s own sentences', () => {
    expect(uploadFailureMessage(new Error('Only JPEG, PNG and WebP photos can be added.'))).toBe('Only JPEG, PNG and WebP photos can be added.');
    expect(uploadFailureMessage(new UncheckableVideoError('This video can’t be checked.'), { video: true })).toBe('This video can’t be checked.');
  });

  it('says plainly what the browser or a library threw, its own words left for the console', () => {
    const decode = new DOMException('The source image could not be decoded.', 'EncodingError');
    expect(uploadFailureMessage(decode)).toBe(PHOTO_UPLOAD_FAILED);
    expect(uploadFailureMessage(new TypeError('Cannot read properties of undefined (reading ‘photoId’)'), { video: true })).toBe(VIDEO_UPLOAD_FAILED);
    expect(warn).toHaveBeenCalledWith('[upload]', decode);
    expect(uploadFailureMessage(new Error(''))).toBe(PHOTO_UPLOAD_FAILED);
    expect(uploadFailureMessage(undefined, { video: true })).toBe(VIDEO_UPLOAD_FAILED);
    expect(PHOTO_UPLOAD_FAILED).toBe('That photo couldn’t be uploaded. Please try again later.');
    expect(VIDEO_UPLOAD_FAILED).toBe('That video couldn’t be uploaded. Please try again later.');
  });
});
