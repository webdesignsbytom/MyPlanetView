/** Starts or pauses `video` (the play button, or a click on the picture); a play() the browser refuses is let go. */
export function togglePlay(video) {
  if (!video) return;
  if (video.paused || video.ended) video.play()?.catch?.(() => {});
  else video.pause();
}
