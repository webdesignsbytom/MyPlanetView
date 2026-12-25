import { useEffect, useRef } from 'react';

// A video's link (docs/API.md "Videos") is Mux's HLS playlist (`….m3u8`).
// Apple's browsers (Safari, and every browser on an iPhone) play HLS themselves; everywhere
// else hls.js (its light build, loaded only then) feeds the same <video> through Media Source
// Extensions, and the browser's own HLS only if hls.js can't run there. As Mux's own player
// does: Chrome's own HLS refused a Mux video that hls.js plays ("media error 4", 25 Dec 2026,
// the first real upload). Any other link (a plain MP4: mock mode's files) is played as it is.
export const isHlsUrl = (url) => /\.m3u8(?:[?#]|$)/i.test(String(url || ''));
const canPlayHlsNatively = (video) => Boolean(video.canPlayType('application/vnd.apple.mpegurl'));
// Safari and the browsers on an iPhone or iPad (all WebKit, all "Apple Computer, Inc.")
const isApple = () => /^Apple/.test(globalThis.navigator?.vendor || '');

/**
 * Attach `url` to the <video> in `videoRef`. `onFail(why)` runs when it can't be played (hls.js
 * missing or unsupported, or a fatal error it couldn't recover from: `why` says which, for the
 * console); the element's own
 * error and "no picture" cases stay with the component. How it's playing ('native' or
 * 'hls') is set as the element's `data-playback`, for the tests.
 */
export default function useVideoSource(videoRef, url, onFail) {
  const onFailRef = useRef(onFail);
  useEffect(() => {
    onFailRef.current = onFail;
  });

  useEffect(() => {
    const video = videoRef.current;
    if (!video || !url) return undefined;
    let cancelled = false;
    let hls = null;
    const fail = (why) => {
      if (!cancelled) onFailRef.current?.(why);
    };
    const markPlayback = (mode) => {
      video.dataset.playback = mode;
    };

    const playNatively = () => {
      markPlayback('native');
      video.src = url;
    };

    if (!isHlsUrl(url) || (isApple() && canPlayHlsNatively(video))) {
      playNatively();
    } else {
      import('hls.js/light').then(
        ({ default: Hls }) => {
          if (cancelled) return;
          if (!Hls.isSupported()) {
            if (canPlayHlsNatively(video)) playNatively();
            else fail('hls.js isn’t supported in this browser');
            return;
          }
          hls = new Hls({ capLevelToPlayerSize: true });
          let recovered = false;
          hls.on(Hls.Events.ERROR, (_event, data) => {
            if (!data.fatal) return;
            // A decoding hiccup can usually be recovered from once
            if (data.type === Hls.ErrorTypes.MEDIA_ERROR && !recovered) {
              recovered = true;
              hls.recoverMediaError();
              return;
            }
            fail(`hls.js: ${data.type} ${data.details}${data.response?.code ? ` (HTTP ${data.response.code})` : ''}`);
          });
          markPlayback('hls');
          hls.loadSource(url);
          hls.attachMedia(video);
        },
        () => fail('hls.js didn’t load'),
      );
    }

    return () => {
      cancelled = true;
      hls?.destroy();
      delete video.dataset.playback;
      video.removeAttribute('src');
      video.load();
    };
  }, [videoRef, url]);
}
