import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import CelebrationOutline from '@/components/map/celebration/CelebrationOutline';
import { ANTARCTICA_POLAR } from '@/utils/map/antarcticaPolar';

describe('CelebrationOutline', () => {
  it('draws Antarctica as seen from above the South Pole, not the map’s flat strip', () => {
    const { container } = render(<CelebrationOutline code='AQ' name='Antarctica' />);
    const svg = container.querySelector('[data-celebration-outline="AQ"]');
    expect(svg).not.toBeNull();
    expect(svg.getAttribute('data-outline-detail')).toBe('polar');
    expect(svg.getAttribute('viewBox')).toBe(ANTARCTICA_POLAR.viewBox);
    expect(svg.querySelectorAll('path').length).toBe(ANTARCTICA_POLAR.paths.length);
  });

  it('is roughly round, as a view from the pole is, not a wide strip', () => {
    const [, , w, h] = ANTARCTICA_POLAR.viewBox.split(' ').map(Number);
    expect(w / h).toBeGreaterThan(0.8);
    expect(w / h).toBeLessThan(1.4);
  });
});
