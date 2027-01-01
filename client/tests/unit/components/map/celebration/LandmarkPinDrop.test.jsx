import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import LandmarkPinDrop from '@/components/map/celebration/LandmarkPinDrop';
import { CELEBRATION_TIMING } from '@/utils/map/celebrations';
import { modelById } from '@/utils/map/celebrationModels';

// 25 Dec 2026, the user's pick from the celebration lab, in place of the plane landing
describe('LandmarkPinDrop', () => {
  it('drops a gold pin, its point on the middle, with rings going out from it as it lands', () => {
    const { container } = render(<LandmarkPinDrop model={modelById('eiffel-tower')} />);
    const pin = container.querySelector('[data-celebration-pin]');
    expect(pin.getAttribute('class')).toContain('celebration-pin');
    expect(pin.getAttribute('class')).toContain('-translate-y-full');
    expect(pin.getAttribute('aria-hidden')).toBe('true');
    expect(pin.querySelector('path').getAttribute('class')).toContain('fill-poster-gold-light');
    expect(container.querySelector('[data-celebration-rings]').style.getPropertyValue('--ring-delay')).toBe(`${CELEBRATION_TIMING.landmark.rings}s`);
    expect(container.querySelector('[data-celebration-plane]')).toBeNull();
  });

  it('springs the model up from its foot, held to the picture so it never runs under the pass', () => {
    const { container } = render(<LandmarkPinDrop model={modelById('eiffel-tower')} />);
    const model = container.querySelector('[data-celebration-model="eiffel-tower"]');
    const rise = model.parentElement;
    expect(rise.hasAttribute('data-celebration-rise')).toBe(true);
    expect(rise.className).toContain('celebration-rise');
    // Its row a set height, so the model's full height is the picture's
    expect(rise.className).toContain('grid-rows-[minmax(0,1fr)]');
    expect(rise.className).toContain('h-full');
    expect(model.className).toContain('h-full!');
    expect(model.className).toContain('max-h-full');
    expect(model.className).toContain('object-contain');
  });

  it('drops only the pin when there is neither a model nor a landmark', () => {
    const { container } = render(<LandmarkPinDrop />);
    expect(container.querySelector('[data-celebration-pin]')).not.toBeNull();
    expect(container.querySelector('[data-celebration-rise]')).toBeNull();
  });
});
