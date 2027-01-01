import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';
import RollingCount from '@/components/common/RollingCount';
import CountUpPill, { SHOWN_MS } from '@/components/common/CountUpPill';

// A count going up by one after a tick (25 Dec 2026): the digits that change roll, the pill goes
const strips = (container) => [...container.querySelectorAll('[data-rolling-digit]')].map((strip) => strip.textContent);

describe('RollingCount', () => {
  it('rolls only the digits that change, and is read as the new number', () => {
    const { container } = render(<RollingCount from={12} to={13} />);
    expect(container.querySelector('[data-rolling-count]').getAttribute('data-rolling-count')).toBe('13');
    expect(container.querySelector('.sr-only').textContent).toBe('13');
    expect(strips(container)).toEqual(['23']);
  });

  it('carries a 9 and keeps its columns when the number gains a digit', () => {
    const { container } = render(<RollingCount from={9} to={10} />);
    // The tens come up from a figure space (as wide as a digit), the units from 9 to 0
    expect(strips(container)).toEqual(['\u20071', '90']);
    const { container: hundred } = render(<RollingCount from={199} to={200} />);
    expect(strips(hundred)).toEqual(['12', '90', '90']);
  });
});

describe('CountUpPill', () => {
  afterEach(() => vi.useRealTimers());

  it('shows the label and the new number, and says when it has gone', () => {
    vi.useFakeTimers();
    const onDone = vi.fn();
    const { container } = render(<CountUpPill label='Capitals' from={4} to={5} onDone={onDone} />);
    const pill = container.querySelector('[data-count-up]');
    expect(pill.getAttribute('role')).toBe('status');
    expect(pill.getAttribute('data-count-up')).toBe('5');
    expect(pill.textContent).toContain('Capitals');
    act(() => vi.advanceTimersByTime(SHOWN_MS - 1));
    expect(onDone).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(1));
    expect(onDone).toHaveBeenCalledTimes(1);
  });
});
