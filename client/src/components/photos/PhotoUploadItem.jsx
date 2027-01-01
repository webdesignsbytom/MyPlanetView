import React from 'react';
// Components
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { STAGE_LABELS, VIDEO_STAGE_LABELS } from '@/utils/photos/uploadStages';
import { MB } from '@/utils/functions/sizes';
import { UNPLACED_TITLE } from '@/utils/photos/photoFolders';

// Big uploads (videos) also say how far they've got in megabytes
const BIG_UPLOAD_BYTES = 20 * MB;
const megabytes = (bytes) => Math.round(bytes / MB).toLocaleString('en-GB');

// A note's "Unplaced photos" as a way there (2 Jan 2027, the browser test run's finding 16: the
// note named a place only the statistics' button led to), when `onShowUnplaced` is given
function NoteWords({ note, onShowUnplaced }) {
  const at = onShowUnplaced ? note.indexOf(UNPLACED_TITLE) : -1;
  if (at < 0) return note;
  return (
    <>
      {note.slice(0, at)}
      <button type='button' onClick={onShowUnplaced} className='cursor-pointer font-medium underline underline-offset-2' data-upload-unplaced=''>
        {UNPLACED_TITLE}
      </button>
      {note.slice(at + UNPLACED_TITLE.length)}
    </>
  );
}

// One file in the upload list: where it's got to, and why it failed if it did. `onShowUnplaced`:
// its note's "Unplaced photos" opens the album's section of them.
function PhotoUploadItem({ item, onShowUnplaced = null }) {
  const percent = Math.round((item.progress || 0) * 100);
  const labels = item.video ? VIDEO_STAGE_LABELS : STAGE_LABELS;
  const big = item.total > BIG_UPLOAD_BYTES;
  return (
    <li className='grid gap-1 text-sm'>
      <div className='grid grid-cols-rev gap-2'>
        <span className='truncate font-medium'>{item.name}</span>
        <span className={item.stage === 'failed' ? 'text-status-critical' : item.stage === 'done' ? 'text-status-good' : ''}>
          {labels[item.stage]}
          {item.stage === 'uploading' ? ` ${percent}%` : ''}
          {item.stage === 'uploading' && big ? ` (${megabytes(item.sent)} of ${megabytes(item.total)} MB)` : ''}
        </span>
      </div>
      {/* Filled in the site's progress bar's colour (ProgressBar; 16 Dec 2026, the user's wish) */}
      {item.stage === 'uploading' ? (
        <div className='h-1.5 overflow-hidden rounded-full bg-colour3' aria-hidden='true' data-upload-bar=''>
          <div className='h-full bg-poster-red-deep transition-[width]' style={{ width: `${percent}%` }} />
        </div>
      ) : null}
      {item.stage === 'uploading' && item.video ? (
        <p className='text-xs opacity-80'>Keep this page open until it’s added.</p>
      ) : null}
      {/* Why it wasn't added, in the site's error box (2 Jan 2027, the browser test run's finding
          50: "a custom error container and message"; a line of red words until then) */}
      <InlineAlert>{item.error}</InlineAlert>
      {item.stage === 'done' && item.note ? (
        <p className='text-xs opacity-80'>
          <NoteWords note={item.note} onShowUnplaced={onShowUnplaced} />
        </p>
      ) : null}
    </li>
  );
}

export default PhotoUploadItem;
