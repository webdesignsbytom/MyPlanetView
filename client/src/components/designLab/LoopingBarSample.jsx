import React, { useEffect, useState } from 'react';
// Components
import PhotoUploadItem from '@/components/photos/PhotoUploadItem';
import ProgressBar from '@/components/common/ProgressBar';

// The bars fill over BAR_MS, stay full for HOLD_MS, then start again
export const BAR_MS = 6000;
const HOLD_MS = 1000;
const TICK_MS = 100;
const MB = 1024 * 1024;
const VIDEO_BYTES = 180 * MB;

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
 * The design lab's progress bars (dev server only, /dev/design-lab), each the site's own
 * component, filling and starting again for ever: `type` `upload` (a file in the upload list),
 * or `video` (the site's progress bar, ProgressBar, as the video maker shows it).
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
  return (
    <div className='grid gap-2'>
      <p className='text-sm'>Making the video… {percent}%</p>
      <ProgressBar value={percent} label='Making the video' />
    </div>
  );
}

export default LoopingBarSample;
