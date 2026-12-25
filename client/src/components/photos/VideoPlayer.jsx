import React, { useRef, useState } from 'react';
// Icons
import { FaDownload, FaFilm } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import VideoControls from '@/components/photos/VideoControls';
// Hooks
import useVideoSource, { isHlsUrl } from '@/hooks/useVideoSource';
// Utils
import { spokenVideoLength } from '@/utils/photos/videoLength';
import { togglePlay } from '@/utils/photos/playPause';
import NewTabHint from '@/components/common/NewTabHint';

// The album's full-screen viewer: on its black with no frame, as its photos are (21 Dec 2026, the
// user's wish: no cream frame round a photo; it had one)
const FRAME = 'max-h-[70vh] w-full min-w-0 bg-photo-stage object-contain';
// `fill` (the photo viewer's black photo area, a fixed size: 17 Dec 2026): as big as the area allows
const FILL_FRAME = 'size-full min-h-0 min-w-0 object-contain';
// The picture over its controls (VideoControls); in full screen, the whole screen on black. Never
// wider or taller than its place, whatever the size of the video or its still (min-w-0, min-h-0)
const BOX = 'grid grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] [&:fullscreen]:bg-photo-stage';
const FILL_BOX = `${BOX} size-full min-h-0 min-w-0`;
// Can't play: its still over the words saying so, the words always in sight (25 Dec 2026: a big
// still pushed them out of the photo viewer's area)
const FAILED_FILL_BOX = 'grid size-full min-h-0 min-w-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] gap-2 p-3';
const FULLSCREEN_PICTURE = '[:fullscreen>&]:size-full [:fullscreen>&]:max-h-none';
const CARD = 'grid min-h-48 content-center justify-items-center gap-3 border-8 border-poster-cream bg-poster-cream p-6 text-center text-poster-ink shadow-paper';

/** A video still being converted, or one Mux couldn't convert (editors only see these). */
function VideoStateCard({ state, checking, onRefresh }) {
  const failed = state === 'FAILED';
  return (
    <figure className={CARD} role='status'>
      <FaFilm aria-hidden='true' className={`text-4xl ${failed ? 'text-status-critical' : 'text-poster-red'}`} />
      <p className='font-travel text-xl'>{failed ? 'This video couldn’t be prepared' : 'Getting this video ready'}</p>
      <p className='max-w-prose text-sm'>
        {failed
          ? 'Mux couldn’t convert this file, so it can’t play. Delete it, then add the file again or another one.'
          : 'Mux is converting it so every browser can play it. This usually takes a minute or two, and this page checks again by itself.'}
      </p>
      {!failed && onRefresh ? (
        <Button quiet busy={checking} onClick={onRefresh}>
          Check now
        </Button>
      ) : null}
    </figure>
  );
}

/**
 * A video in the photo viewer (docs/API.md, "Videos"). A ready one plays from Mux's HLS
 * link (useVideoSource: the browser's own HLS, else hls.js) over its poster
 * frame, with its own controls always on show under it (VideoControls). One still converting,
 * or that failed, shows a card saying so (`onRefresh` asks
 * again). If this browser can't play it after all, it says so; a plain file (mock mode)
 * is offered to download instead. `fill`: as big as the box it's in allows (the photo viewer's
 * photo area), on its black, with no frame.
 */
function VideoPlayer({ photo, checking = false, onRefresh, fill = false }) {
  const frame = fill ? FILL_FRAME : FRAME;
  const videoRef = useRef(null);
  const boxRef = useRef(null);
  const [failedUrl, setFailedUrl] = useState(null);
  const failed = !photo.videoUrl || failedUrl === photo.videoUrl;
  const fail = (why) => {
    // Why, for whoever looks at the console (the page says only that it can't play)
    const error = videoRef.current?.error;
    console.warn('[VideoPlayer] This video can’t play:', typeof why === 'string' ? why : error ? `media error ${error.code} ${error.message}` : 'no picture');
    setFailedUrl(photo.videoUrl);
  };
  useVideoSource(videoRef, failed ? null : photo.videoUrl, fail);

  if (photo.videoState === 'PROCESSING' || photo.videoState === 'FAILED') {
    return <VideoStateCard state={photo.videoState} checking={checking} onRefresh={onRefresh} />;
  }

  if (failed) {
    return (
      <figure className={fill ? FAILED_FILL_BOX : 'grid gap-2'} data-video-failed=''>
        {photo.displayUrl ? <img src={photo.displayUrl} alt='' className={frame} /> : null}
        <figcaption role='status' className='grid justify-items-start gap-2 text-sm'>
          <span className='font-medium'>This browser can’t play this video.</span>
          {photo.videoUrl && !isHlsUrl(photo.videoUrl) ? (
            <a
              href={photo.videoUrl}
              download
              target='_blank'
              rel='noreferrer'
              className='btn-paper grid grid-cols-reg items-center gap-2 [--btn-leading:1.5rem] [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] [--btn-size:1.125rem]'
            >
              <FaDownload aria-hidden='true' />
              Download to watch
              <NewTabHint />
            </a>
          ) : (
            <span>Try it in another browser, or on another device.</span>
          )}
        </figcaption>
      </figure>
    );
  }

  return (
    <figure ref={boxRef} className={fill ? FILL_BOX : BOX} data-video-box=''>
      <video
        key={photo.videoUrl}
        ref={videoRef}
        poster={photo.displayUrl || undefined}
        // Its own shape from the start, so its box doesn't change size as its poster and first
        // frame arrive (a video with no size is 300 by 150 until then: 21 Dec 2026)
        width={photo.width || undefined}
        height={photo.height || undefined}
        playsInline
        preload='metadata'
        aria-label={photo.durationS ? `Video, ${spokenVideoLength(photo.durationS)}` : 'Video'}
        onError={fail}
        // Sound but no picture: a video codec this browser lacks
        onLoadedMetadata={(e) => {
          if (!e.currentTarget.videoWidth) fail('sound but no picture (a video codec this browser lacks)');
        }}
        // A click on the picture plays or pauses it, as the browser's own controls did
        onClick={() => togglePlay(videoRef.current)}
        className={`${frame} cursor-pointer ${FULLSCREEN_PICTURE}`}
      />
      {/* Keyed to the link as the video is, so it follows the new element when the link changes */}
      <VideoControls key={photo.videoUrl} videoRef={videoRef} boxRef={boxRef} durationS={photo.durationS} />
    </figure>
  );
}

export default VideoPlayer;
