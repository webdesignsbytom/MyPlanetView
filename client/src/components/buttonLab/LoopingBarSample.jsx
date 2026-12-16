import React, { useEffect, useState } from 'react';
// Components
import PhotoUploadItem from '@/components/photos/PhotoUploadItem';
import PrintDownloadPart from '@/components/photos/PrintDownloadPart';
import VideoProgressBar from '@/components/travelVideos/VideoProgressBar';

// The bars fill over BAR_MS, stay full for HOLD_MS, then start again
export const BAR_MS = 6000;
const HOLD_MS = 1000;
const TICK_MS = 100;
const MB = 1024 * 1024;
const VIDEO_BYTES = 180 * MB;
const ZIP_PHOTOS = 87;
const ZIP_BYTES = 412 * MB;

// How full a looping bar is (0 to 1), for ever
function useLoopingShare() {
  const [share, setShare] = useState(0);
  useEffect(() => {
    const startedAt = Date.now();
    const timer = window.setInterval(() => setShare(Math.min(1, ((Date.now() - startedAt) % (BAR_MS + HOLD_MS)) / BAR_MS)), TICK_MS);
    return () => window.clearInterval(timer);
  }, []);
  return share;
}

/**
 * The button lab's progress bars (dev server only, /dev/button-lab), each the site's own
 * component, filling and starting again for ever: `type` `upload` (a file in the upload list),
 * `zip` (Print or download's, the browser's own bar) or `video` (the video maker's).
 */
function LoopingBarSample({ type }) {
  const share = useLoopingShare();
  const percent = Math.round(share * 100);
  if (type === 'upload') {
    return (
      <ul className='grid gap-3'>
        <PhotoUploadItem item={{ name: 'IMG_2041.jpg', stage: 'uploading', progress: share }} />
        <PhotoUploadItem item={{ name: 'Ha Long Bay.mp4', video: true, stage: 'uploading', progress: share, sent: share * VIDEO_BYTES, total: VIDEO_BYTES }} />
      </ul>
    );
  }
  if (type === 'zip') {
    return (
      <PrintDownloadPart
        label='Save the photos of Vietnam'
        run={{ done: Math.round(share * ZIP_PHOTOS), count: ZIP_PHOTOS, bytes: Math.round(share * ZIP_BYTES), totalBytes: ZIP_BYTES }}
        onStop={() => {}}
      />
    );
  }
  return (
    <div className='grid gap-2'>
      <p className='text-sm'>Making the video… {percent}%</p>
      <VideoProgressBar percent={percent} />
    </div>
  );
}

export default LoopingBarSample;
