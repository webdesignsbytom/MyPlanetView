// Why a video can't play, said in the console (the page says only that it can't): the reason
// given (useVideoSource's hls.js error, "sound but no picture"), else the element's own error.
// 25 Dec 2026: Chrome's own HLS refused the first real Mux video, and nothing said why.

/** The reason in words: `why` when it's words, else the <video>'s MediaError, else "no picture". */
export function videoFailureReason(why, video) {
  if (typeof why === 'string') return why;
  const error = video?.error;
  return error ? `media error ${error.code}${error.message ? ` ${error.message}` : ''}` : 'no picture';
}

/** console.warn('[where] This video can’t play:', reason) */
export function warnVideoFailure(where, why, video) {
  console.warn(`[${where}] This video can’t play:`, videoFailureReason(why, video));
}
