// Where an upload has got to, in words: the upload list's rows (PhotoUploadItem) and the small
// previews' names (PhotoUploadPreview) say the same.
export const STAGE_LABELS = Object.freeze({
  waiting: 'Waiting',
  reading: 'Reading the date and place',
  resizing: 'Making the copies',
  uploading: 'Uploading',
  saving: 'Saving',
  done: 'Added',
  failed: 'Not added',
});
// A video's own steps (utils/photos/uploadVideo.js)
export const VIDEO_STAGE_LABELS = Object.freeze({
  ...STAGE_LABELS,
  reading: 'Reading the video',
  cleaning: 'Taking out the location',
});

/** An upload's stage in words, with how far it's got while it's sending. */
export function stageLabel(item) {
  const label = (item.video ? VIDEO_STAGE_LABELS : STAGE_LABELS)[item.stage] || '';
  return item.stage === 'uploading' ? `${label} ${Math.round((item.progress || 0) * 100)}%` : label;
}

/** Still on its way: neither added nor refused. */
export const isPending = (item) => item.stage !== 'done' && item.stage !== 'failed';
