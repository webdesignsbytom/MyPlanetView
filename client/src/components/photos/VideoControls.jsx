import React, { useEffect, useState } from 'react';
// Icons
import { FaCompress, FaExpand, FaPause, FaPlay, FaVolumeMute, FaVolumeUp } from 'react-icons/fa';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import RangeInput from '@/components/ui/RangeInput';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
// Utils
import { formatVideoLength, spokenVideoLength } from '@/utils/photos/videoLength';
import { togglePlay } from '@/utils/photos/playPause';

// What the bar follows on the video
const EVENTS = ['play', 'pause', 'playing', 'waiting', 'canplay', 'seeked', 'timeupdate', 'durationchange', 'loadedmetadata', 'volumechange', 'ended', 'emptied', 'error'];
// Events after which it isn't waiting for the next part any more
const DONE_WAITING = new Set(['playing', 'canplay', 'seeked', 'pause', 'ended', 'emptied', 'error']);
// HTMLMediaElement.HAVE_FUTURE_DATA: enough to play on from here
const HAVE_FUTURE_DATA = 3;

const positive = (n) => (Number.isFinite(n) && n > 0 ? n : 0);

/**
 * The album's video controls, always on show under the picture (25 Dec 2026, the user's wish:
 * the browser's own faded away while a video played, so a still opening shot looked as if
 * nothing was happening). Play and pause (a spinner in it while the next part loads), the time
 * gone and the whole, where it is (drag to move), sound on and off, and full screen: `boxRef`
 * (the player with this bar, so the bar stays), else the phone's own full-screen player.
 * `durationS` is the length until the video knows its own.
 */
function VideoControls({ videoRef, boxRef, durationS }) {
  const [state, setState] = useState({ paused: true, waiting: false, time: 0, duration: positive(durationS), muted: false });
  const [fullscreen, setFullscreen] = useState({ can: false, on: false });

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return undefined;
    const update = (e) => {
      const type = e?.type;
      setState((now) => ({
        paused: video.paused,
        waiting: type === 'waiting' ? true : type === 'play' ? video.readyState < HAVE_FUTURE_DATA : DONE_WAITING.has(type) ? false : now.waiting,
        time: video.currentTime || 0,
        duration: positive(video.duration) || positive(durationS),
        muted: video.muted,
      }));
    };
    for (const name of EVENTS) video.addEventListener(name, update);
    update();
    return () => {
      for (const name of EVENTS) video.removeEventListener(name, update);
    };
  }, [videoRef, durationS]);

  useEffect(() => {
    const box = boxRef.current;
    const can = Boolean(document.fullscreenEnabled && box?.requestFullscreen) || typeof videoRef.current?.webkitEnterFullscreen === 'function';
    const onChange = () => setFullscreen({ can, on: Boolean(box) && document.fullscreenElement === box });
    onChange();
    document.addEventListener('fullscreenchange', onChange);
    return () => document.removeEventListener('fullscreenchange', onChange);
  }, [boxRef, videoRef]);

  const seek = (e) => {
    const video = videoRef.current;
    const to = Number(e.target.value);
    if (!video || !Number.isFinite(to)) return;
    video.currentTime = to;
    setState((now) => ({ ...now, time: to }));
  };

  const toggleSound = () => {
    const video = videoRef.current;
    if (video) video.muted = !video.muted;
  };

  const toggleFullscreen = () => {
    const box = boxRef.current;
    if (document.fullscreenElement) document.exitFullscreen?.()?.catch?.(() => {});
    else if (document.fullscreenEnabled && box?.requestFullscreen) box.requestFullscreen()?.catch?.(() => {});
    else videoRef.current?.webkitEnterFullscreen?.();
  };

  const { paused, waiting, duration, muted } = state;
  const time = duration ? Math.min(state.time, duration) : state.time;
  const loading = !paused && waiting;
  // Whole seconds gone, and at the end the whole length (both rounded alike: 0:03 / 0:03, never 0:02 / 0:03)
  const gone = duration && time >= duration - 0.05 ? duration : Math.floor(time);

  return (
    <div
      className='grid grid-cols-[auto_auto_minmax(0,1fr)_auto_auto] items-center gap-3 px-3 py-2 text-atlas-cream'
      // Dragging along the bar moves through the video, never on to the next photo (the album
      // viewer's swipe)
      onPointerDown={(e) => e.stopPropagation()}
      onPointerUp={(e) => e.stopPropagation()}
      data-video-controls=''
    >
      <MapIconButton
        quiet
        label={paused ? 'Play the video' : 'Pause the video'}
        onClick={() => togglePlay(videoRef.current)}
        data-video-play={paused ? 'paused' : loading ? 'loading' : 'playing'}
      >
        {loading ? <LoadingSpinner xs /> : paused ? <FaPlay aria-hidden='true' /> : <FaPause aria-hidden='true' />}
      </MapIconButton>
      <p className='text-sm tabular-nums' aria-hidden='true' data-video-time=''>
        {`${formatVideoLength(gone)} / ${formatVideoLength(duration)}`}
      </p>
      <RangeInput
        min={0}
        max={duration || 0}
        step={0.1}
        value={time}
        onChange={seek}
        disabled={!duration}
        aria-label='Where in the video'
        aria-valuetext={`${spokenVideoLength(gone)} of ${spokenVideoLength(duration)}`}
        data-video-seek=''
      />
      <MapIconButton quiet label={muted ? 'Turn the sound on' : 'Turn the sound off'} onClick={toggleSound} data-video-sound={muted ? 'off' : 'on'}>
        {muted ? <FaVolumeMute aria-hidden='true' /> : <FaVolumeUp aria-hidden='true' />}
      </MapIconButton>
      {fullscreen.can ? (
        <MapIconButton quiet label={fullscreen.on ? 'Leave full screen' : 'Full screen'} onClick={toggleFullscreen} data-video-fullscreen={fullscreen.on ? 'on' : 'off'}>
          {fullscreen.on ? <FaCompress aria-hidden='true' /> : <FaExpand aria-hidden='true' />}
        </MapIconButton>
      ) : (
        <span />
      )}
    </div>
  );
}

export default VideoControls;
