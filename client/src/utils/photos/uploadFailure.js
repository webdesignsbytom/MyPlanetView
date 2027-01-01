// What a photo or video that wasn't added says in the upload box (PhotoUploader). 2 Jan 2027, the
// browser test run's finding 50: a failed video said "Mux POST /video/v1/uploads failed (400)",
// naming the video service and its API path. The server now answers such a failure in plain words
// (docs/API.md "Videos"); here, the same goes for what the browser or a library throws itself (a
// TypeError, a DOMException such as "The source image could not be decoded"), which is said
// plainly instead, its own words left for the console.

export const PHOTO_UPLOAD_FAILED = 'That photo couldn’t be uploaded. Please try again later.';
export const VIDEO_UPLOAD_FAILED = 'That video couldn’t be uploaded. Please try again later.';

// The errors the upload's own steps throw, each with a sentence written for people: a plain
// Error (uploadPhoto's, uploadVideo's, putFile's, streamUpload's) or a video with no movie box
// (videoFile.js's UncheckableVideoError)
const OWN_ERRORS = new Set(['Error', 'UncheckableVideoError']);

/** The sentence for `err`: the server's or the site's own, else the plain one for a photo or video. */
export function uploadFailureMessage(err, { video = false } = {}) {
  // The API client's words: the server's message, or its own for no answer (api/client.js)
  if (typeof err?.friendlyMessage === 'string' && err.friendlyMessage) return err.friendlyMessage;
  if (err instanceof Error && OWN_ERRORS.has(err.name) && err.message) return err.message;
  if (err) console.warn('[upload]', err);
  return video ? VIDEO_UPLOAD_FAILED : PHOTO_UPLOAD_FAILED;
}
