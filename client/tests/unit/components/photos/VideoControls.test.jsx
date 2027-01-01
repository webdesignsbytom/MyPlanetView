import React, { useRef } from 'react';
import { describe, it, expect, vi, afterEach } from 'vitest';
import { render, screen, fireEvent, act } from '@testing-library/react';
import VideoControls from '@/components/photos/VideoControls';
import { togglePlay } from '@/utils/photos/playPause';

// jsdom's <video> neither plays nor loads: each test sets what the element reports and fires
// its events, as a browser would
function Player({ durationS, onParentPointerDown }) {
  const videoRef = useRef(null);
  const boxRef = useRef(null);
  return (
    <div onPointerDown={onParentPointerDown}>
      <figure ref={boxRef} data-box=''>
        <video ref={videoRef} />
        <VideoControls videoRef={videoRef} boxRef={boxRef} durationS={durationS} />
      </figure>
    </div>
  );
}

const video = () => document.querySelector('video');
const set = (props) => {
  for (const [name, value] of Object.entries(props)) Object.defineProperty(video(), name, { value, configurable: true, writable: true });
};
const fire = (type) => act(() => video().dispatchEvent(new Event(type)));
const playButton = () => document.querySelector('[data-video-play]');
const time = () => document.querySelector('[data-video-time]').textContent;

afterEach(() => {
  delete document.fullscreenEnabled;
  delete document.fullscreenElement;
});

describe('VideoControls', () => {
  it('shows play, the time and the length from the start, before the video knows its own', () => {
    render(<Player durationS={30} />);
    expect(playButton().getAttribute('aria-label')).toBe('Play the video');
    expect(time()).toBe('0:00 / 0:30');
    const seek = screen.getByLabelText('Where in the video');
    expect(seek.disabled).toBe(false);
    expect(seek.getAttribute('aria-valuetext')).toBe('0 seconds of 30 seconds');
  });

  it('plays, with a spinner in the button until the picture moves, then pauses', () => {
    render(<Player durationS={30} />);
    const play = vi.fn(() => Promise.resolve());
    const pause = vi.fn();
    set({ play, pause, paused: true, readyState: 1 });
    fireEvent.click(playButton());
    expect(play).toHaveBeenCalled();

    set({ paused: false });
    fire('play');
    expect(playButton().getAttribute('data-video-play')).toBe('loading');
    expect(playButton().getAttribute('aria-label')).toBe('Pause the video');
    fire('playing');
    expect(playButton().getAttribute('data-video-play')).toBe('playing');
    fire('waiting');
    expect(playButton().getAttribute('data-video-play')).toBe('loading');
    fire('playing');

    fireEvent.click(playButton());
    expect(pause).toHaveBeenCalled();
    set({ paused: true });
    fire('pause');
    expect(playButton().getAttribute('data-video-play')).toBe('paused');
  });

  it('counts the time as it plays, and the video’s own length once it knows it', () => {
    render(<Player durationS={30} />);
    set({ currentTime: 12.7, duration: 35.4 });
    fire('timeupdate');
    expect(time()).toBe('0:12 / 0:35');
    expect(screen.getByLabelText('Where in the video').getAttribute('aria-valuetext')).toBe('12 seconds of 35 seconds');
    // At its end, the whole length, rounded as the length is
    set({ currentTime: 35.4, paused: true, ended: true });
    fire('ended');
    expect(time()).toBe('0:35 / 0:35');
    set({ duration: 2.6, currentTime: 2.6 });
    fire('timeupdate');
    expect(time()).toBe('0:03 / 0:03');
  });

  it('moves through the video along the bar', () => {
    render(<Player durationS={30} />);
    set({ currentTime: 0 });
    fireEvent.change(screen.getByLabelText('Where in the video'), { target: { value: '20' } });
    expect(video().currentTime).toBe(20);
    expect(time()).toBe('0:20 / 0:30');
  });

  it('turns the sound off and on', () => {
    render(<Player durationS={30} />);
    set({ muted: false });
    fireEvent.click(screen.getByLabelText('Turn the sound off'));
    expect(video().muted).toBe(true);
    fire('volumechange');
    fireEvent.click(screen.getByLabelText('Turn the sound on'));
    expect(video().muted).toBe(false);
  });

  it('goes full screen with its bar, and comes back', () => {
    document.fullscreenEnabled = true;
    const requestFullscreen = vi.fn(() => Promise.resolve());
    HTMLElement.prototype.requestFullscreen = requestFullscreen;
    render(<Player durationS={30} />);
    fireEvent.click(screen.getByLabelText('Full screen'));
    expect(requestFullscreen.mock.contexts[0]).toBe(document.querySelector('[data-box]'));

    document.fullscreenElement = document.querySelector('[data-box]');
    act(() => document.dispatchEvent(new Event('fullscreenchange')));
    document.exitFullscreen = vi.fn(() => Promise.resolve());
    fireEvent.click(screen.getByLabelText('Leave full screen'));
    expect(document.exitFullscreen).toHaveBeenCalled();
    delete HTMLElement.prototype.requestFullscreen;
    delete document.exitFullscreen;
  });

  it('has no full-screen button where the browser can’t do it', () => {
    render(<Player durationS={30} />);
    expect(screen.queryByLabelText('Full screen')).toBeNull();
  });

  it('keeps a drag along the bar from swiping to the next photo', () => {
    const onParentPointerDown = vi.fn();
    render(<Player durationS={30} onParentPointerDown={onParentPointerDown} />);
    fireEvent.pointerDown(screen.getByLabelText('Where in the video'));
    expect(onParentPointerDown).not.toHaveBeenCalled();
  });
});

describe('togglePlay', () => {
  it('plays a paused or ended video, lets a refused play go, and pauses a playing one', async () => {
    const refused = Promise.reject(new Error('NotAllowedError'));
    const el = { paused: true, ended: false, play: vi.fn(() => refused), pause: vi.fn() };
    togglePlay(el);
    expect(el.play).toHaveBeenCalled();
    await expect(refused).rejects.toThrow();
    togglePlay({ ...el, paused: false, ended: true });
    expect(el.play).toHaveBeenCalledTimes(2);
    togglePlay({ ...el, paused: false });
    expect(el.pause).toHaveBeenCalled();
    expect(() => togglePlay(null)).not.toThrow();
  });
});
