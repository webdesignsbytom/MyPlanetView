import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import ProgressBar from '@/components/common/ProgressBar';

// The site's one progress bar (22 Dec 2026, the user's wish: one look across the site, never the
// browser's own green bar): the video maker's, used by the zips, the import and the photo scan too
describe('ProgressBar', () => {
  const bar = (props) => render(<ProgressBar label='Photos read' {...props} />).container.querySelector('[role="progressbar"]');

  it('is a named progress bar filled to its percent', () => {
    const element = bar({ value: 42 });
    expect(element.getAttribute('aria-label')).toBe('Photos read');
    expect(element.getAttribute('aria-valuemin')).toBe('0');
    expect(element.getAttribute('aria-valuemax')).toBe('100');
    expect(element.getAttribute('aria-valuenow')).toBe('42');
    expect(element.firstElementChild.style.width).toBe('42%');
  });

  it('counts out of its own maximum', () => {
    const element = bar({ value: 3, max: 12 });
    expect(element.getAttribute('aria-valuemax')).toBe('12');
    expect(element.getAttribute('aria-valuenow')).toBe('3');
    expect(element.firstElementChild.style.width).toBe('25%');
  });

  it('never fills past its ends, and an empty count is empty', () => {
    expect(bar({ value: 150 }).firstElementChild.style.width).toBe('100%');
    expect(bar({ value: -5 }).firstElementChild.style.width).toBe('0%');
    expect(bar({ value: 0, max: 0 }).firstElementChild.style.width).toBe('0%');
    expect(bar({ value: undefined }).getAttribute('aria-valuenow')).toBe('0');
  });

  it('is the site’s rounded gold bar, never the browser’s own', () => {
    const { container } = render(<ProgressBar value={10} label='Making the video' />);
    expect(container.querySelector('progress')).toBeNull();
    const element = container.querySelector('[data-progress-bar]');
    expect(element.className).toContain('rounded-full');
    expect(element.firstElementChild.className).toContain('bg-poster-red-deep');
  });
});
