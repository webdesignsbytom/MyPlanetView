import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import VideoProgressBar from '@/components/travelVideos/VideoProgressBar';

// The video maker's bar, its own component since 16 Dec 2026 so the button lab shows this one
describe('VideoProgressBar', () => {
  it('is a named progress bar filled to its percent', () => {
    const { container } = render(<VideoProgressBar percent={42} />);
    const bar = container.querySelector('[role="progressbar"]');
    expect(bar.getAttribute('aria-label')).toBe('Making the video');
    expect(bar.getAttribute('aria-valuemin')).toBe('0');
    expect(bar.getAttribute('aria-valuemax')).toBe('100');
    expect(bar.getAttribute('aria-valuenow')).toBe('42');
    expect(bar.firstElementChild.style.width).toBe('42%');
  });
});
