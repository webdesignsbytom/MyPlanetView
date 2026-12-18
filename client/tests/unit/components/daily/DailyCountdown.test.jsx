// The time to the next daily landmark, between two gold lines.
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import DailyCountdown from '@/components/daily/DailyCountdown';

afterEach(() => vi.useRealTimers());

describe('the countdown', () => {
  it('says the time to UTC midnight, in figures and for screen readers in words', () => {
    vi.useFakeTimers({ toFake: ['Date'], now: new Date('2026-12-10T21:30:00Z') });
    render(<DailyCountdown />);
    const countdown = document.querySelector('[data-daily-countdown]');
    expect(countdown.textContent).toMatch(/^Next landmark in 02:30:00/);
    expect(countdown.querySelector('.sr-only').textContent).toMatch(/2 hours and 30 minutes/);
    // A line either side, unread
    expect([...countdown.parentElement.children].map((part) => part.getAttribute('aria-hidden'))).toEqual(['true', null, 'true']);
  });
});
