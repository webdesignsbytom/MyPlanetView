// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { captionText, photoCaption } from '@/utils/photos/photoCaption';
import { photoLabel } from '@/utils/photos/photoLabel';
import { photoName } from '@/utils/photos/albumLayout';

// 19 Dec 2026, the user's wish: "always capitalise the first letter of the caption"
describe('captionText', () => {
  it('gives the caption a capital first letter, the rest as typed', () => {
    expect(captionText('saffs sadasd')).toBe('Saffs sadasd');
    expect(captionText('canals at dusk in AMSTERDAM')).toBe('Canals at dusk in AMSTERDAM');
    expect(captionText('Already right')).toBe('Already right');
  });

  it('works for letters beyond English, and leaves a number or emoji first as it is', () => {
    expect(captionText('éclair in Paris')).toBe('Éclair in Paris');
    expect(captionText('ölüdeniz')).toBe('Ölüdeniz');
    expect(captionText('3 days in Rome')).toBe('3 days in Rome');
    expect(captionText('🌅 sunrise')).toBe('🌅 sunrise');
  });

  it('trims it, and gives nothing for none', () => {
    expect(captionText('  boat trip ')).toBe('Boat trip');
    expect(captionText('   ')).toBe('');
    expect(captionText(null)).toBe('');
    expect(captionText(undefined)).toBe('');
  });

  it('reads a photo’s caption, or none', () => {
    expect(photoCaption({ caption: 'harbour at night' })).toBe('Harbour at night');
    expect(photoCaption({})).toBe('');
    expect(photoCaption(null)).toBe('');
  });
});

describe('where a caption is shown', () => {
  it('names a photo, a video and a list row with the capital', () => {
    expect(photoLabel({ caption: 'boat trip' })).toBe('Boat trip');
    expect(photoLabel({ kind: 'VIDEO', durationS: 42, caption: 'over the nile' })).toBe('Video, 42 seconds: Over the nile');
    expect(photoName({ caption: 'petra at night' }, 'Petra, Jordan')).toBe('Petra at night');
  });
});
