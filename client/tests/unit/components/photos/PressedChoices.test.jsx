import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PressedChoices from '@/components/photos/PressedChoices';

const OPTIONS = [
  { key: 'all', label: 'Every photo (9)' },
  { key: 't2012', label: 'Vietnam 2012 (3)' },
];

describe('PressedChoices', () => {
  it('is a labelled group of buttons, the chosen one pressed', () => {
    const onChange = vi.fn();
    render(<PressedChoices label='Vietnam: photos by trip' name='country-trip' options={OPTIONS} value='all' onChange={onChange} />);
    expect(screen.getByRole('group', { name: 'Vietnam: photos by trip' })).toBeTruthy();
    expect(screen.getByText('Every photo (9)').getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByText('Vietnam 2012 (3)').getAttribute('aria-pressed')).toBe('false');
    fireEvent.click(screen.getByText('Vietnam 2012 (3)'));
    expect(onChange).toHaveBeenCalledWith('t2012');
  });

  // 15 Dec 2026, the user's wish: the dashed outlines didn't look pressable; a key, not the blue pill
  it('draws the others as keys with a solid edge and a ledge, and the chosen one pressed in', () => {
    render(<PressedChoices label='Trips' name='country-trip' options={OPTIONS} value='all' onChange={vi.fn()} />);
    const up = screen.getByText('Vietnam 2012 (3)').className;
    const down = screen.getByText('Every photo (9)').className;
    expect(up).not.toContain('border-dashed');
    expect(up).toContain('rounded-md');
    expect(up).toContain('shadow-[0_3px_0_var(--poster-brown)]');
    expect(up).not.toContain('btn-paper');
    expect(down).toContain('translate-y-[3px]');
    expect(down).toContain('shadow-none');
  });
});
