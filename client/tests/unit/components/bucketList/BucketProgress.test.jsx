import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import BucketProgress from '@/components/bucketList/BucketProgress';

describe('BucketProgress', () => {
  it('says how far the list is over a meter, and never names the next badge', () => {
    const { container } = render(<BucketProgress progress={{ items: 2, done: 1 }} />);
    const box = container.querySelector('[data-bucket-progress]');
    expect(box.textContent).toBe('1 of 2 done');
    expect(box.querySelector('[role="meter"]').getAttribute('aria-valuenow')).toBe('1');
    // 14 Dec 2026, the user's wish: "4 more for Half way" on a two-thing list made no sense
    expect(box.textContent).not.toMatch(/more for/);
  });

  it('shows nothing for an empty list', () => {
    const { container } = render(<BucketProgress progress={{ items: 0, done: 0 }} />);
    expect(container.innerHTML).toBe('');
  });
});
