import React from 'react';
import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import BrandWordmark from '@/components/common/BrandWordmark';

// The logo is the passport office stamp (26 Dec 2026, the user's word): drawn, not a picture,
// and decorative, as what holds it names the site
describe('BrandWordmark', () => {
  it('draws the passport office stamp with the name round its top, and no picture', () => {
    const { container } = render(<BrandWordmark />);
    const stamp = container.querySelector('[data-brand-logo] [data-passport-office-stamp]');
    expect(stamp).not.toBeNull();
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toContain('MY PLANET VIEW');
    expect(container.querySelector('img, picture')).toBeNull();
  });

  it.each([
    ['md', 'w-16'],
    ['lg', 'w-32'],
    ['xl', 'max-w-32'],
  ])('size %s is %s wide', (size, width) => {
    const { container } = render(<BrandWordmark size={size} />);
    expect(container.querySelector('[data-brand-logo]').className).toContain(width);
  });
});
