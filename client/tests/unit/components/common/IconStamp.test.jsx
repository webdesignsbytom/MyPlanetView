import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import IconStamp from '@/components/common/IconStamp';
import PictureLoading from '@/components/common/PictureLoading';

// The loading pages' stamp, shared by the panels' loading pages and the pictures still loading
// (16 Dec 2026, the user's wish: the same stamp and ring over a picture as on the album)
describe('IconStamp', () => {
  it('is a decorative round stamp with its icon, filling its box', () => {
    const { container } = render(<IconStamp icon={<i data-icon='' />} />);
    const stamp = container.firstChild;
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.className).toContain('aspect-square');
    expect(stamp.className).toContain('w-full');
    expect(stamp.querySelector('[data-icon]')).not.toBeNull();
    expect(stamp.querySelector('[data-busy-ring]')).toBeNull();
  });

  it('turns a dashed ring round it while busy, still with reduced motion', () => {
    const ring = render(<IconStamp busy icon={<i />} />).container.querySelector('[data-busy-ring]');
    expect(ring.className).toContain('border-dashed');
    expect(ring.className).toContain('motion-safe:animate-[spin_5s_linear_infinite]');
  });
});

describe('PictureLoading', () => {
  it('lays the busy stamp over the middle of its picture, two fifths as wide, at most 7rem', () => {
    const { container } = render(<PictureLoading icon={<i data-icon='' />} />);
    const layer = container.querySelector('[data-picture-loading]');
    expect(layer.getAttribute('aria-hidden')).toBe('true');
    expect(layer.className).toContain('absolute inset-0');
    expect(layer.className).toContain('pointer-events-none');
    expect(layer.firstChild.className).toContain('w-2/5');
    expect(layer.firstChild.className).toContain('max-w-28');
    expect(layer.querySelector('[data-busy-ring]')).not.toBeNull();
    expect(layer.querySelector('[data-icon]')).not.toBeNull();
  });
});
