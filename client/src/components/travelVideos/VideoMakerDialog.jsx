import React, { useEffect, useId, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import RadioInput from '@/components/ui/RadioInput';
// Utils
import { VIDEO_KINDS } from '@/utils/travelVideos/videoRules';
import { askedSeconds } from '@/utils/travelVideos/videoLength';
import { canShareFile, downloadImage, shareImage } from '@/utils/shareCard/shareImage';
import { trackKeepsakeMade } from '@/utils/analytics/siteActions';
import { CompanyName } from '@/utils/constants/constants';

// What it says while it works: loading the data, then drawing and encoding
const STAGE_WORDS = { photos: 'Choosing your photos…', passport: 'Opening your passport…', drawing: 'Making the video…' };
export const WEBM_NOTE =
  'This browser made a WebM video, which some apps (Instagram and TikTok among them) may refuse. Chrome, Edge or Safari make an MP4 that every app takes.';
const FAILED = 'The video couldn’t be made. Please try again.';

/**
 * A video of your travels for TikTok, Reels and Shorts (10 Dec 2026, job 8; utils/travelVideos/):
 * a map reveal, a photo slideshow or the passport flicked through, upright, 10 to 30 seconds, no
 * music. Made in the browser, nothing sent anywhere; then shared with the phone's share sheet
 * where it takes a video, else saved. `hasPhotos` whether the map has photos to play (the
 * slideshow is offered only then). Never on a share link (the map page doesn't offer it there).
 */
function VideoMakerDialog({ map, design = null, showStrings = true, hasPhotos = true, onClose }) {
  const uid = useId();
  const [kind, setKind] = useState('reveal');
  const [work, setWork] = useState({ phase: 'choose' });
  const [note, setNote] = useState({ text: '', error: false });
  const controllerRef = useRef(null);
  const percentRef = useRef(-1);

  // Stop the work when the dialog closes; let the video's address go when it's replaced
  useEffect(() => () => controllerRef.current?.abort(), []);
  const url = work.phase === 'made' ? work.url : null;
  useEffect(() => (url ? () => URL.revokeObjectURL(url) : undefined), [url]);

  const make = async () => {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    percentRef.current = -1;
    setNote({ text: '', error: false });
    setWork({ phase: 'making', stage: 'drawing', share: 0 });
    try {
      const { makeTravelVideo } = await import('@/utils/travelVideos/makeTravelVideo');
      const video = await makeTravelVideo(kind, {
        map,
        design,
        showStrings,
        seconds: askedSeconds(),
        signal: controller.signal,
        onProgress: ({ stage, share }) => {
          // Only when the whole percent moves: a frame a time would re-render 900 times
          const percent = Math.floor(share * 100);
          if (percent === percentRef.current && stage === 'drawing') return;
          percentRef.current = percent;
          if (!controller.signal.aborted) setWork({ phase: 'making', stage, share });
        },
      });
      if (controller.signal.aborted) return;
      trackKeepsakeMade('video');
      setWork({ phase: 'made', video, kind, url: URL.createObjectURL(video.blob) });
    } catch (err) {
      if (controller.signal.aborted || err?.name === 'AbortError') return;
      setWork({ phase: 'choose' });
      setNote({ text: err?.message || FAILED, error: true });
    }
  };

  const stop = () => {
    controllerRef.current?.abort();
    setWork({ phase: 'choose' });
    setNote({ text: 'Stopped.', error: false });
  };

  const save = () => {
    downloadImage(work.video.blob, work.video.fileName);
    setNote({ text: `Saved as ${work.video.fileName}.`, error: false });
  };

  const share = async () => {
    try {
      const shared = await shareImage(work.video.blob, {
        fileName: work.video.fileName,
        title: map.name,
        text: `Made with ${CompanyName}`,
        contentType: 'video',
        method: 'video',
      });
      if (shared) setNote({ text: 'Shared.', error: false });
    } catch {
      setNote({ text: 'It couldn’t be shared from here: save it, then post it from your phone’s app.', error: true });
    }
  };

  const making = work.phase === 'making';
  const percent = making ? Math.round(work.share * 100) : 0;
  const shareable = work.phase === 'made' && canShareFile(work.video.blob, work.video.fileName);

  return createPortal(
    <Modal title='Make a video' onClose={onClose}>
      <div className='grid gap-4' data-video-maker>
        <p className='text-sm'>
          A short video of your travels for TikTok, Instagram Reels or YouTube Shorts: upright, 10 to 30 seconds, made on this device. It has
          no music, so add a sound in the app when you post it.
        </p>
        <fieldset className='grid gap-2' disabled={making} data-video-kinds>
          <legend className='text-sm font-semibold'>Which video?</legend>
          {VIDEO_KINDS.map((choice) => {
            const off = choice.id === 'slideshow' && !hasPhotos;
            return (
              <RadioInput
                key={choice.id}
                id={`${uid}-${choice.id}`}
                name={`${uid}-kind`}
                value={choice.id}
                checked={kind === choice.id}
                disabled={off}
                onChange={() => {
                  setKind(choice.id);
                  setNote({ text: '', error: false });
                }}
                label={
                  <span className='grid text-sm'>
                    <span className='font-semibold'>{choice.name}</span>
                    <span className='opacity-80'>{off ? 'Add some photos to your map first.' : choice.blurb}</span>
                  </span>
                }
              />
            );
          })}
        </fieldset>

        {making ? (
          <div className='grid gap-2' data-video-making>
            <p aria-live='polite' className='text-sm'>
              {STAGE_WORDS[work.stage] ?? STAGE_WORDS.drawing} {work.stage === 'drawing' ? `${percent}%` : ''}
            </p>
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
            <Button quiet onClick={stop}>
              Stop
            </Button>
          </div>
        ) : (
          <Button onClick={make}>{work.phase === 'made' && work.kind === kind ? 'Make it again' : 'Make the video'}</Button>
        )}

        {work.phase === 'made' ? (
          <div className='grid gap-3' data-video-made={work.kind} data-video-type={work.video.type}>
            <video
              src={work.url}
              controls
              playsInline
              muted
              loop
              aria-label={`Your video: ${map.name}`}
              className='aspect-[9/16] max-h-[60vh] max-w-full justify-self-center border-2 border-poster-brown bg-field'
              data-video-preview
            />
            {work.video.webm ? (
              <p className='text-sm' data-video-webm>
                {WEBM_NOTE}
              </p>
            ) : null}
            <div className='grid gap-2 sm:grid-cols-2'>
              {shareable ? <Button onClick={share}>Share</Button> : null}
              <Button quiet={shareable} onClick={save}>
                Save the video
              </Button>
            </div>
          </div>
        ) : null}

        <p aria-live='polite' role={note.error ? 'alert' : undefined} className={`text-sm ${note.error ? 'font-medium text-status-critical' : ''}`} data-video-note>
          {note.text}
        </p>
      </div>
    </Modal>,
    document.body,
  );
}

export default VideoMakerDialog;
