import React from 'react';

// The video maker's bar while it makes a video (VideoMakerDialog), `percent` 0 to 100. Its own
// component so the design lab's loading section (/dev/design-lab) shows this one, not a copy.
function VideoProgressBar({ percent }) {
  return (
    <div
      role='progressbar'
      aria-label='Making the video'
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={percent}
      className='h-3 overflow-hidden rounded-full border border-poster-brown bg-field'
    >
      <div className='h-full bg-poster-red-deep' style={{ width: `${percent}%` }} />
    </div>
  );
}

export default VideoProgressBar;
