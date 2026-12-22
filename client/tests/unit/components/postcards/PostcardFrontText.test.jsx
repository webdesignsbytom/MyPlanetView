// The words on a postcard's front (components/postcards/PostcardFrontText.jsx): presets, and
// three rows to edit
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import PostcardFrontText from '@/components/postcards/PostcardFrontText';

const preset = (value) => document.querySelector(`[data-postcard-preset="${value}"]`);
const row = (i) => document.querySelector(`[data-postcard-front-line="${i}"]`);
const LINES = ['Greetings from', 'Peru', 'Machu Picchu'];

describe('PostcardFrontText', () => {
  it('shows the three rows as they stand, the preset they match pressed', () => {
    render(<PostcardFrontText lines={LINES} place='Peru' landmark='Machu Picchu' onChange={vi.fn()} />);
    expect([0, 1, 2].map((i) => row(i).value)).toEqual(LINES);
    expect(row(0).maxLength).toBe(40);
    expect(preset('greetings').getAttribute('aria-pressed')).toBe('true');
    expect(preset('hello').getAttribute('aria-pressed')).toBe('false');
  });

  it('fills the rows from a preset', () => {
    const onChange = vi.fn();
    render(<PostcardFrontText lines={LINES} place='Peru' landmark='Machu Picchu' onChange={onChange} />);
    fireEvent.click(preset('hello'));
    expect(onChange).toHaveBeenCalledWith(['Hello from', 'Peru', 'Machu Picchu']);
    fireEvent.click(preset('wish'));
    expect(onChange).toHaveBeenLastCalledWith(['Wish you were here in', 'Peru', '']);
  });

  it('changes one row at a time, keeping the others', () => {
    const onChange = vi.fn();
    render(<PostcardFrontText lines={LINES} place='Peru' landmark='Machu Picchu' onChange={onChange} />);
    fireEvent.change(row(1), { target: { value: 'Cusco' } });
    expect(onChange).toHaveBeenCalledWith(['Greetings from', 'Cusco', 'Machu Picchu']);
  });

  it('can’t be changed while it’s disabled', () => {
    render(<PostcardFrontText lines={LINES} place='Peru' landmark='' onChange={vi.fn()} disabled />);
    expect(row(0).disabled).toBe(true);
    expect(preset('memories').disabled).toBe(true);
  });
});
