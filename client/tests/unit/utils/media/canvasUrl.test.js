// A public file a canvas reads is asked for under its canvas mark (utils/media/canvasUrl.js)
import { describe, expect, it } from 'vitest';
import { forCanvas } from '@/utils/media/canvasUrl';

describe('forCanvas', () => {
  it('marks a public file, after its own query when it has one', () => {
    expect(forCanvas('https://media.example/oneShotPhotos/lion-1200.webp')).toBe('https://media.example/oneShotPhotos/lion-1200.webp?canvas=1');
    expect(forCanvas('https://media.example/a.webp?v=2')).toBe('https://media.example/a.webp?v=2&canvas=1');
  });

  it('leaves a signed link, a relative one and nothing as they are', () => {
    const signed = 'https://bucket.example/photo.webp?X-Amz-Signature=abc';
    expect(forCanvas(signed)).toBe(signed);
    expect(forCanvas('/local-media/oneShotPhotos/lion-1200.webp')).toBe('/local-media/oneShotPhotos/lion-1200.webp');
    expect(forCanvas(null)).toBeNull();
  });
});
