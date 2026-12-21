import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import FittedPhoto from '@/components/photos/FittedPhoto';

// 21 Dec 2026, the user's report: photos opened alone or full screen "keep seeming to try to resize
// after loading … blurry or cropped or load a smaller version over the top": the thumbnail stayed
// behind the photo, where one of another shape showed round it
// What shows under the picture: its thumbnail as a background, or nothing ('')
const underIt = (img) => img.style.backgroundImage;

describe('FittedPhoto', () => {
  const draw = (props = {}) => {
    const view = render(<FittedPhoto sources={['/d/1.jpg']} placeholder='/t/1.jpg' alt='Ha Long Bay' {...props} />);
    return { ...view, img: screen.getByAltText('Ha Long Bay') };
  };

  it('fills its box, the picture its own shape in it', () => {
    const { img } = draw({ className: 'rounded-lg' });
    for (const name of ['size-full', 'object-contain', 'min-h-0', 'min-w-0', 'rounded-lg']) expect(img.className).toContain(name);
    expect(img.className).not.toMatch(/\bmax-[hw]-full\b/);
  });

  it('shows the thumbnail in the photo’s place, the same size, until the photo has loaded', () => {
    const { img } = draw();
    expect(img.getAttribute('src')).toBe('/d/1.jpg');
    expect(img.getAttribute('style')).toContain('/t/1.jpg');
    // Contained as the photo is, so the two are one size and shape
    for (const name of ['bg-contain', 'bg-center', 'bg-no-repeat']) expect(img.className).toContain(name);
    expect(img.hasAttribute('data-photo-loaded')).toBe(false);
    fireEvent.load(img);
    // Gone: nothing ever shows round the photo or through it
    expect(underIt(img)).toBe('');
    expect(img.hasAttribute('data-photo-loaded')).toBe(true);
  });

  it('counts a photo already in the browser’s cache as loaded at once', () => {
    const complete = vi.spyOn(HTMLImageElement.prototype, 'complete', 'get').mockReturnValue(true);
    const width = vi.spyOn(HTMLImageElement.prototype, 'naturalWidth', 'get').mockReturnValue(1600);
    try {
      const { img } = draw();
      expect(underIt(img)).toBe('');
      expect(img.hasAttribute('data-photo-loaded')).toBe(true);
    } finally {
      complete.mockRestore();
      width.mockRestore();
    }
  });

  it('keeps the link it has, and moves on to the next only when it fails, then to the thumbnail', () => {
    const { img, rerender } = draw();
    fireEvent.load(img);
    // A fresher link arriving later: the one loaded stays, so nothing loads again
    rerender(<FittedPhoto sources={['/d/1.jpg', '/d/1.jpg?fresh']} placeholder='/t/1.jpg' alt='Ha Long Bay' />);
    expect(img.getAttribute('src')).toBe('/d/1.jpg');
    expect(underIt(img)).toBe('');
    fireEvent.error(img);
    expect(img.getAttribute('src')).toBe('/d/1.jpg?fresh');
    // The thumbnail under it again while the new link loads
    expect(img.getAttribute('style')).toContain('/t/1.jpg');
    fireEvent.error(img);
    expect(img.getAttribute('src')).toBe('/t/1.jpg');
    // The thumbnail is the picture now: nothing under it
    expect(underIt(img)).toBe('');
  });

  it('shows the thumbnail alone when there’s no bigger copy, with nothing under it', () => {
    const { img } = draw({ sources: [null, undefined] });
    expect(img.getAttribute('src')).toBe('/t/1.jpg');
    expect(underIt(img)).toBe('');
  });

  it('passes the rest to the picture, and calls its own load and error handlers', () => {
    const onLoad = vi.fn();
    const { img } = draw({ width: 1600, height: 1067, 'data-photo-picture': '', onLoad });
    expect(img.getAttribute('width')).toBe('1600');
    expect(img.getAttribute('height')).toBe('1067');
    expect(img.hasAttribute('data-photo-picture')).toBe(true);
    fireEvent.load(img);
    expect(onLoad).toHaveBeenCalledTimes(1);
  });
});
