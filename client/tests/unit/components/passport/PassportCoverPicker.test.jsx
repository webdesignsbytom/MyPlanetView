// The passport cover's colour (26 Nov 2026, the user's wish: "just the cover colour") and its
// lettering, gold or silver (27 Nov 2026, the user's wish: "we need an option for silver or gold
// lettering")
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PassportCoverPicker from '@/components/passport/PassportCoverPicker';
import { COVER_COLOURS, COVER_LETTERINGS, coverBoard, planCoverColour, planLettering } from '@/utils/passport/passportBook';
import { PASSPORT_COLOURS, PASSPORT_LETTERINGS } from '../../../../../server/src/utils/passportCovers.js';

describe('the cover colours', () => {
  it('are the server’s, each a leather token', () => {
    expect(COVER_COLOURS.map((c) => c.id)).toEqual([...PASSPORT_COLOURS]);
    for (const colour of COVER_COLOURS) expect(colour.token).toMatch(/^--cover-[a-z]+$/);
  });

  it('set the board’s colour, or leave the plan’s', () => {
    expect(coverBoard('GREEN')).toEqual({ '--board': 'var(--cover-green)' });
    expect(coverBoard(null)).toBeUndefined();
    expect(coverBoard('PINK')).toBeUndefined();
  });

  it('know each plan’s own', () => {
    expect(planCoverColour({ id: 'FREE' })).toBe('BURGUNDY');
    expect(planCoverColour({ id: 'REGULAR' })).toBe('NAVY');
    expect(planCoverColour({ id: 'PREMIUM' })).toBe('BLACK');
    expect(planCoverColour(null)).toBe('BURGUNDY');
  });
});

describe('the cover’s lettering', () => {
  it('is the server’s gold or silver', () => {
    expect(COVER_LETTERINGS.map((l) => l.id)).toEqual([...PASSPORT_LETTERINGS]);
  });

  it('sets the foil’s three shades, beside the board’s colour, or leaves the plan’s', () => {
    const silver = { '--foil-light': 'var(--foil-silver-light)', '--foil': 'var(--foil-silver)', '--foil-dark': 'var(--foil-silver-dark)' };
    expect(coverBoard(null, 'SILVER')).toEqual(silver);
    expect(coverBoard('TAN', 'GOLD')).toEqual({
      '--board': 'var(--cover-tan)',
      '--foil-light': 'var(--foil-gold-light)',
      '--foil': 'var(--foil-gold)',
      '--foil-dark': 'var(--foil-gold-dark)',
    });
    expect(coverBoard('TAN', null)).toEqual({ '--board': 'var(--cover-tan)' });
    expect(coverBoard(null, 'BRONZE')).toBeUndefined();
  });

  it('knows each plan’s own: Business silver, the others gold', () => {
    expect(planLettering({ id: 'FREE' })).toBe('GOLD');
    expect(planLettering({ id: 'REGULAR' })).toBe('SILVER');
    expect(planLettering({ id: 'PREMIUM' })).toBe('GOLD');
    expect(planLettering(undefined)).toBe('GOLD');
  });
});

describe('PassportCoverPicker', () => {
  const swatch = (id) => document.querySelector(`[data-cover-colour="${id}"] input`);

  const letters = (id) => document.querySelector(`[data-cover-lettering="${id}"] input`);

  it('ticks the plan’s own colour and lettering when none is chosen', () => {
    render(<PassportCoverPicker value={null} plan={{ id: 'REGULAR' }} onChange={() => {}} onLetteringChange={() => {}} />);
    expect(swatch('NAVY').checked).toBe(true);
    expect(document.querySelector('[data-cover-colour="NAVY"]').textContent).toContain('Your plan’s');
    expect(screen.getByLabelText(/Green/).getAttribute('type')).toBe('radio');
    expect(letters('SILVER').checked).toBe(true);
    expect(document.querySelector('[data-cover-lettering="SILVER"]').textContent).toContain('Your plan’s');
    expect(screen.getByText(/sees the colour and lettering chosen/)).toBeTruthy();
    expect([...document.querySelectorAll('legend')].map((l) => l.textContent)).toEqual(['Cover colour', 'Lettering']);
  });

  // 27 Nov 2026, the user's wish: "we need an option for silver or gold lettering"
  it('shows each lettering on the cover’s leather, and hands over the one chosen, null for the plan’s own', () => {
    const onLetteringChange = vi.fn();
    render(<PassportCoverPicker value='GREEN' lettering={null} plan={{ id: 'PREMIUM' }} onChange={() => {}} onLetteringChange={onLetteringChange} />);
    expect(letters('GOLD').checked).toBe(true);
    const silverFace = document.querySelector('[data-cover-lettering="SILVER"] input + span');
    expect(silverFace.style.backgroundColor).toBe('var(--cover-green)');
    expect(silverFace.style.color).toBe('var(--foil-silver)');
    fireEvent.click(letters('SILVER'));
    expect(onLetteringChange).toHaveBeenLastCalledWith('SILVER');
  });

  it('goes back to null when the plan’s own lettering is picked again', () => {
    const onLetteringChange = vi.fn();
    render(<PassportCoverPicker value={null} lettering='GOLD' plan={{ id: 'REGULAR' }} onChange={() => {}} onLetteringChange={onLetteringChange} />);
    expect(letters('GOLD').checked).toBe(true);
    fireEvent.click(letters('SILVER'));
    expect(onLetteringChange).toHaveBeenLastCalledWith(null);
  });

  it('hands over the colour chosen, and null for the plan’s own', () => {
    const onChange = vi.fn();
    render(<PassportCoverPicker value='GREEN' plan={{ id: 'FREE' }} onChange={onChange} />);
    expect(swatch('GREEN').checked).toBe(true);
    fireEvent.click(swatch('TAN'));
    expect(onChange).toHaveBeenLastCalledWith('TAN');
    fireEvent.click(swatch('BURGUNDY'));
    expect(onChange).toHaveBeenLastCalledWith(null);
  });

  it('waits while it saves, and says why it couldn’t', () => {
    render(<PassportCoverPicker value={null} plan={{ id: 'PREMIUM' }} onChange={() => {}} onLetteringChange={() => {}} busy error='Offline.' />);
    expect(swatch('GREEN').disabled).toBe(true);
    expect(letters('SILVER').disabled).toBe(true);
    expect(screen.getByRole('alert').textContent).toBe('Offline.');
  });
});
