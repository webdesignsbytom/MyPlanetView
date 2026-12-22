import React from 'react';
// Icons
import { FaCheck, FaImage, FaTimes } from 'react-icons/fa';
// Utils
import { stageLabel } from '@/utils/photos/uploadStages';

/**
 * One photo on its way up, small (18 Dec 2026, the user's wish: "they have a very small preview
 * below"): its picture (`item.preview`, the file's own, else a picture icon) in the site's white
 * photo frame whatever its stage (21 Dec 2026, the user's wish: every photo's frame white), dimmed
 * with a thin bar filling while it's sent, a gold seal with a tick once it's added, a red cross if
 * it wasn't. Its name and where it's got to are its words, for screen readers (and why it failed,
 * under the previews: PhotoUploader).
 */
function PhotoUploadPreview({ item }) {
  const done = item.stage === 'done';
  const failed = item.stage === 'failed';
  const percent = Math.round((item.progress || 0) * 100);
  return (
    <li
      className='relative grid aspect-square overflow-hidden border-2 border-photo-white bg-photo-stage shadow-paper'
      data-upload-preview={item.stage}
      title={item.name}
    >
      {item.preview ? (
        <img src={item.preview} alt='' draggable={false} className={`h-full w-full object-cover ${done ? '' : 'opacity-50'}`} />
      ) : (
        <FaImage aria-hidden='true' className='place-self-center text-xl text-poster-cream/70' />
      )}
      <span className='sr-only'>{`${item.name}: ${stageLabel(item)}`}</span>
      {done ? (
        <span aria-hidden='true' className='atlas-seal absolute right-0.5 top-0.5 grid size-4 place-items-center text-[0.5rem]'>
          <FaCheck />
        </span>
      ) : failed ? (
        <span aria-hidden='true' className='absolute inset-0 grid place-items-center bg-photo-stage/50 text-lg text-status-critical'>
          <FaTimes />
        </span>
      ) : (
        <span aria-hidden='true' className='absolute inset-x-1 bottom-1 h-1 overflow-hidden rounded-full bg-colour3' data-upload-bar=''>
          <span className='block h-full bg-poster-red-deep transition-[width]' style={{ width: `${percent}%` }} />
        </span>
      )}
    </li>
  );
}

export default PhotoUploadPreview;
