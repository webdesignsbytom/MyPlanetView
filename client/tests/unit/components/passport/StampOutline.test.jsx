import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import StampOutline from '@/components/passport/StampOutline';

describe('StampOutline', () => {
  // 24 Dec 2026, the user's wish: "apply the stamp changes from the dev page site wide", the stamp
  // still to get among the passport's stamps
  it('draws its dotted outline worn through its own filter, the same every time; clean when asked', () => {
    const { container, unmount } = render(<StampOutline landmarkId='lm-7' />);
    const wear = container.querySelector('[data-stamp-wear]');
    expect(wear.getAttribute('filter')).toBe(`url(#${container.querySelector('filter').id})`);
    expect(wear.querySelector('[stroke-dasharray]')).not.toBeNull();
    const seed = wear.getAttribute('data-stamp-wear');
    unmount();
    expect(render(<StampOutline landmarkId='lm-7' />).container.querySelector('[data-stamp-wear]').getAttribute('data-stamp-wear')).toBe(seed);
    expect(render(<StampOutline landmarkId='lm-7' worn={false} />).container.querySelector('[data-stamp-wear], filter')).toBeNull();
  });
});
