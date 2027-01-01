import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import OneShotGlint from '@/components/map/celebration/OneShotGlint';
import { CELEBRATION_TIMING } from '@/utils/map/celebrations';

const PHOTO = { webp: 'https://photos.example/leopard.webp', avif: 'https://photos.example/leopard.avif', width: 800, height: 600 };

// 25 Dec 2026, the user's pick from the celebration lab (its 9, Glint), in place of the camera's
// flash and the rings: "the circles that expand are terrible and dont really make sense"
describe('OneShotGlint', () => {
  it('drops in a white print, a little tilted, its photo developing', () => {
    const { container } = render(<OneShotGlint photoUrl='https://photos.example/own.webp' />);
    const print = container.querySelector('[data-celebration-print]');
    expect(print.className).toContain('celebration-print-drop');
    expect(print.className).toContain('bg-photo-white');
    expect(print.className).toContain('-rotate-2');
    // The map's own photo of it first
    const img = print.querySelector('img');
    expect(img.getAttribute('src')).toBe('https://photos.example/own.webp');
    expect(img.className).toContain('celebration-develop');
  });

  it('runs a shine across the photo once the print has landed, and three gold sparkles at its corners after it', () => {
    const { container } = render(<OneShotGlint photo={PHOTO} />);
    const glint = container.querySelector('[data-celebration-glint]');
    expect(glint.className).toContain('celebration-glint');
    expect(glint.style.getPropertyValue('--glint-delay')).toBe(`${CELEBRATION_TIMING.oneShot.glint}s`);
    // Kept to the photo, not the frame
    expect(glint.parentElement.className).toContain('overflow-hidden');
    const sparkles = [...container.querySelectorAll('[data-celebration-sparkle]')];
    expect(sparkles).toHaveLength(3);
    for (const sparkle of sparkles) {
      expect(sparkle.getAttribute('class')).toContain('celebration-sparkle');
      expect(sparkle.getAttribute('class')).toContain('fill-poster-gold-light');
      expect(parseFloat(sparkle.style.getPropertyValue('--sparkle-delay'))).toBeGreaterThan(CELEBRATION_TIMING.oneShot.glint);
    }
  });

  it('shows its photo from Commons when the map has none of its own, and no rings or flash', () => {
    const { container } = render(<OneShotGlint photo={PHOTO} />);
    expect(container.querySelector('picture source').getAttribute('srcset')).toBe(PHOTO.avif);
    expect(container.querySelector('picture').getAttribute('class')).toContain('celebration-develop');
    expect(container.querySelector('[data-celebration-rings]')).toBeNull();
    expect(container.querySelector('[data-celebration-flash]')).toBeNull();
  });
});
