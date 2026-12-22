// The postcard's fonts (components/postcards/PostcardFontPicker.jsx): radio cards, each with a
// swatch in its own face
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import PostcardFontPicker from '@/components/postcards/PostcardFontPicker';
import { FRONT_FACES, MESSAGE_FACES } from '@/utils/postcards/drawPostcard';

const card = (value) => document.querySelector(`[data-postcard-font="${value}"]`);

describe('PostcardFontPicker', () => {
  it('offers the front’s three lettering styles, the one chosen checked, each named and described', () => {
    render(<PostcardFontPicker group='front' value='serif' onChange={vi.fn()} />);
    expect(document.querySelector('legend').textContent).toBe('Lettering on the front');
    expect([...document.querySelectorAll('[data-postcard-font]')].map((el) => el.dataset.postcardFont)).toEqual(['block', 'serif', 'comic']);
    expect(card('serif').querySelector('input').checked).toBe(true);
    expect(card('block').querySelector('input').checked).toBe(false);
    expect(card('comic').textContent).toContain('Fun and rounded');
  });

  it('offers the message’s four hands, each swatch in its own face (italic included)', () => {
    render(<PostcardFontPicker group='message' value='script' onChange={vi.fn()} />);
    expect(document.querySelector('legend').textContent).toBe('Handwriting for your message');
    expect([...document.querySelectorAll('[data-postcard-font]')].map((el) => el.dataset.postcardFont)).toEqual(['script', 'pen', 'typed', 'letter']);
    const swatch = (value) => card(value).querySelector('[aria-hidden]');
    expect(swatch('typed').style.fontFamily).toContain('Special Elite');
    expect(swatch('pen').style.fontFamily).toContain('Caveat');
    expect(swatch('letter').style.fontStyle).toBe('italic');
    expect(swatch('script').style.fontStyle).toBe('');
    expect(Object.keys(MESSAGE_FACES)).toHaveLength(4);
    expect(Object.keys(FRONT_FACES)).toHaveLength(3);
  });

  it('chooses one, unless it’s disabled', () => {
    const onChange = vi.fn();
    const { rerender } = render(<PostcardFontPicker group='message' value='script' onChange={onChange} />);
    fireEvent.click(card('typed').querySelector('input'));
    expect(onChange).toHaveBeenCalledWith('typed');
    rerender(<PostcardFontPicker group='message' value='script' onChange={onChange} disabled />);
    expect(card('pen').querySelector('input').disabled).toBe(true);
  });
});
