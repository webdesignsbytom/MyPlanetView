// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { isPending, stageLabel } from '@/utils/photos/uploadStages';

describe('uploadStages', () => {
  it('says where an upload has got to, with how far while it’s sent', () => {
    expect(stageLabel({ stage: 'waiting' })).toBe('Waiting');
    expect(stageLabel({ stage: 'uploading', progress: 0.426 })).toBe('Uploading 43%');
    expect(stageLabel({ stage: 'uploading' })).toBe('Uploading 0%');
    expect(stageLabel({ stage: 'done' })).toBe('Added');
    expect(stageLabel({ stage: 'failed' })).toBe('Not added');
    expect(stageLabel({ stage: 'reading' })).toBe('Reading the date and place');
    expect(stageLabel({ stage: 'reading', video: true })).toBe('Reading the video');
    expect(stageLabel({ stage: 'cleaning', video: true })).toBe('Taking out the location');
  });

  it('is pending until it’s added or refused', () => {
    expect(['waiting', 'reading', 'resizing', 'uploading', 'saving'].every((stage) => isPending({ stage }))).toBe(true);
    expect(isPending({ stage: 'done' })).toBe(false);
    expect(isPending({ stage: 'failed' })).toBe(false);
  });
});
