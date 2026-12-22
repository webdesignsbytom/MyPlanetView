import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CopyFieldButton from '@/components/common/CopyFieldButton';

describe('CopyFieldButton', () => {
  it('is a copy icon named for what it copies, at the right of its field, its whole height by default', () => {
    const onCopy = vi.fn();
    render(<CopyFieldButton onCopy={onCopy} label='Copy link' data-extra='x' />);
    const button = screen.getByRole('button', { name: 'Copy link' });
    expect(button.getAttribute('title')).toBe('Copy link');
    expect(button.getAttribute('data-copied')).toBe('false');
    expect(button.getAttribute('data-extra')).toBe('x');
    expect(button.className).toContain('right-1');
    expect(button.className).toContain('inset-y-0.5');
    expect(button.className).toContain('aspect-square');
    expect(button.querySelector('svg')).toBeTruthy();
    fireEvent.click(button);
    expect(onCopy).toHaveBeenCalledTimes(1);
  });

  it('sits in a text box’s top corner, and is ticked once copied, its name unchanged', () => {
    const { container, rerender } = render(<CopyFieldButton place='top' onCopy={() => {}} label='Copy the message and link' />);
    const before = container.querySelector('svg').innerHTML;
    rerender(<CopyFieldButton place='top' copied onCopy={() => {}} label='Copy the message and link' />);
    const button = screen.getByRole('button', { name: 'Copy the message and link' });
    expect(button.className).toContain('top-1');
    expect(button.className).not.toContain('inset-y-0.5');
    expect(button.getAttribute('data-copied')).toBe('true');
    expect(container.querySelector('svg').innerHTML).not.toBe(before);
  });
});
