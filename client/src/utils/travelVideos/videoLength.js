// A video's length asked for while testing (job 8: a three-second reveal): localStorage
// `mpv:videoSeconds`, read only in development, so a build never has it.
// Every other video takes the length its scenes ask for, 10 to 30 seconds.
export const VIDEO_SECONDS_KEY = 'mpv:videoSeconds';

/** The length the tests asked for, in seconds, or undefined. */
export function askedSeconds() {
  if (!import.meta.env.DEV) return undefined;
  try {
    const seconds = Number(window.localStorage.getItem(VIDEO_SECONDS_KEY));
    return seconds > 0 && seconds <= 60 ? seconds : undefined;
  } catch {
    return undefined;
  }
}
