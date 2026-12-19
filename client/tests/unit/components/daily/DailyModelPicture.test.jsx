// The daily landmark's model picture: the site's loading stamp (a dashed ring round a landmark
// stamp) until the picture has loaded (20 Dec 2026, the user's wish), then the model pops in.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import DailyModelPicture from '@/components/daily/DailyModelPicture';

const MODEL = { id: 'test-castle', images: { 320: '/m-320.webp' }, aspect: 1.25 };
const show = () => render(<DailyModelPicture model={MODEL} alt='Today’s landmark, a little 3D model' />);
const box = () => document.querySelector('[data-daily-model-picture]');

describe('the daily landmark’s model picture', () => {
  it('shows the loading stamp, with a landmark in its middle, while the picture loads, the picture keeping its room unseen', () => {
    show();
    expect(box().getAttribute('data-daily-model-picture')).toBe('loading');
    const stamp = box().querySelector('[data-picture-loading]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.querySelector('[data-busy-ring]')).toBeTruthy();
    expect(stamp.querySelector('svg')).toBeTruthy();
    const picture = screen.getByAltText('Today’s landmark, a little 3D model');
    expect(picture.getAttribute('src')).toBe('/m-320.webp');
    expect(picture.getAttribute('width')).toBe('400');
    expect(picture.className).toContain('opacity-0');
    expect(picture.className).not.toContain('animate-model-pop');
  });

  it('takes the stamp away once the picture has loaded, and pops the model in', () => {
    show();
    const picture = screen.getByAltText('Today’s landmark, a little 3D model');
    fireEvent.load(picture);
    expect(box().getAttribute('data-daily-model-picture')).toBe('loaded');
    expect(box().querySelector('[data-picture-loading]')).toBeNull();
    expect(picture.className).not.toContain('opacity-0');
    expect(picture.className).toContain('motion-safe:animate-model-pop');
  });

  it('takes the stamp away if the picture can’t load, leaving its words', () => {
    show();
    fireEvent.error(screen.getByAltText('Today’s landmark, a little 3D model'));
    expect(box().getAttribute('data-daily-model-picture')).toBe('failed');
    expect(box().querySelector('[data-picture-loading]')).toBeNull();
    expect(screen.getByAltText('Today’s landmark, a little 3D model').className).not.toContain('opacity-0');
  });
});
