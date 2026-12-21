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
    expect(coverBoard('ORANGE')).toBeUndefined();
    // Pink, a leather of its own (19 Dec 2026, the user's wish), and purple (21 Dec 2026)
    expect(coverBoard('PINK')).toEqual({ '--board': 'var(--cover-pink)' });
    expect(coverBoard('PURPLE')).toEqual({ '--board': 'var(--cover-purple)' });
  });

  it('know each plan’s own', () => {
    expect(planCoverColour({ id: 'FREE' })).toBe('BURGUNDY');
    expect(planCoverColour({ id: 'REGULAR' })).toBe('NAVY');
    expect(planCoverColour({ id: 'PREMIUM' })).toBe('BLACK');
    expect(planCoverColour(null)).toBe('BURGUNDY');
  });
});

describe('the cover’s lettering', () => {
  it('is the server’s gold, silver or bronze', () => {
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
    expect(coverBoard(null, 'COPPER')).toBeUndefined();
    // Bronze (21 Dec 2026, the user's wish: "i need bronze lettering option")
    expect(coverBoard('PURPLE', 'BRONZE')).toEqual({
      '--board': 'var(--cover-purple)',
      '--foil-light': 'var(--foil-bronze-light)',
      '--foil': 'var(--foil-bronze)',
      '--foil-dark': 'var(--foil-bronze-dark)',
    });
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
    // Each its name alone, never "Your plan’s" under the plan's own (19 Dec 2026, the user's report)
    expect(document.querySelector('[data-cover-colour="NAVY"] > span:last-child').textContent).toBe('Navy');
    expect(screen.getByLabelText(/Green/).getAttribute('type')).toBe('radio');
    expect(letters('SILVER').checked).toBe(true);
    expect(document.querySelector('[data-cover-lettering="SILVER"] > span:last-child').textContent).toBe('Silver');
    expect(document.querySelector('[data-passport-cover-card]').textContent).not.toContain('Your plan');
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

  // 19 Dec 2026, the user's wish: "add a pink passport option"
  it('offers pink, its little passport in the pink leather', () => {
    const onChange = vi.fn();
    render(<PassportCoverPicker value={null} lettering={null} plan={{ id: 'FREE' }} onChange={onChange} onLetteringChange={() => {}} />);
    const pink = document.querySelector('[data-cover-colour="PINK"]');
    expect(pink.textContent).toContain('Pink');
    expect(pink.querySelector('[data-little-passport]').style.backgroundColor).toBe('var(--cover-pink)');
    fireEvent.click(pink.querySelector('input'));
    expect(onChange).toHaveBeenLastCalledWith('PINK');
  });

  // 21 Dec 2026, the user's wishes: "need 1 more colour for passports and i need bronze lettering option"
  it('offers purple, eight in two rows of four or one row from md, and bronze lettering beside gold and silver', () => {
    const onChange = vi.fn();
    const onLetteringChange = vi.fn();
    render(<PassportCoverPicker value={null} lettering={null} plan={{ id: 'FREE' }} onChange={onChange} onLetteringChange={onLetteringChange} />);
    const purple = document.querySelector('[data-cover-colour="PURPLE"]');
    expect(purple.textContent).toContain('Purple');
    expect(purple.querySelector('[data-little-passport]').style.backgroundColor).toBe('var(--cover-purple)');
    fireEvent.click(purple.querySelector('input'));
    expect(onChange).toHaveBeenLastCalledWith('PURPLE');
    const row = document.querySelector('[data-cover-colours]');
    expect(row.children).toHaveLength(8);
    expect(row.className.split(' ')).toEqual(expect.arrayContaining(['grid-cols-4', 'md:grid-cols-8']));
    // Bronze: its little passport in the plan's leather with the bronze foil
    const bronze = document.querySelector('[data-cover-lettering="BRONZE"]');
    expect(bronze.querySelector(':scope > span:last-child').textContent).toBe('Bronze');
    const face = bronze.querySelector('[data-little-passport]');
    expect(face.style.backgroundColor).toBe('var(--cover-burgundy)');
    expect(face.style.color).toBe('var(--foil-bronze)');
    fireEvent.click(bronze.querySelector('input'));
    expect(onLetteringChange).toHaveBeenLastCalledWith('BRONZE');
    const letterings = document.querySelector('[data-cover-letterings]');
    expect(letterings.children).toHaveLength(3);
    expect(letterings.className.split(' ')).toContain('grid-cols-3');
  });

  // 19 Dec 2026, the user's wish: "remove this line under the text. we dont need two lines"
  it('has no rule between its words and the colours, only the heading’s own lines', () => {
    render(<PassportCoverPicker value={null} lettering={null} plan={{ id: 'FREE' }} onChange={() => {}} onLetteringChange={() => {}} />);
    const card = document.querySelector('section[data-passport-cover-card]');
    expect(card.querySelector('.atlas-rule')).toBeNull();
    expect(card.querySelector('header').nextElementSibling.tagName).toBe('FIELDSET');
  });

  // 19 Dec 2026, the user's wish: "make these parts on the passport page match our cool style more"
  it('is its own card under a pass’s header, each choice a little closed passport, the ones in use lifted and ticked', () => {
    render(<PassportCoverPicker value='GREEN' lettering={null} plan={{ id: 'REGULAR' }} onChange={() => {}} onLetteringChange={() => {}} />);
    const card = document.querySelector('section[data-passport-cover-card]');
    expect(card.className).toContain('atlas-card');
    expect(screen.getByRole('heading', { level: 2 }).textContent).toBe('Passport design');
    expect(card.getAttribute('aria-labelledby')).toBe(screen.getByRole('heading', { level: 2 }).id);
    expect(card.querySelector('[data-gold-swash]')).toBeTruthy();
    expect(card.textContent).toContain('Passport office');
    const books = card.querySelectorAll('[data-little-passport]');
    expect(books).toHaveLength(COVER_COLOURS.length + COVER_LETTERINGS.length);
    for (const book of books) expect(book.getAttribute('aria-hidden')).toBe('true');
    // Each colour in the lettering in use (the plan's silver), each lettering on the leather in use
    const navy = document.querySelector('[data-cover-colour="NAVY"] [data-little-passport]');
    expect(navy.style.backgroundColor).toBe('var(--cover-navy)');
    expect(navy.style.color).toBe('var(--foil-silver)');
    const gold = document.querySelector('[data-cover-lettering="GOLD"] [data-little-passport]');
    expect(gold.style.backgroundColor).toBe('var(--cover-green)');
    expect(gold.style.color).toBe('var(--foil-gold)');
    // The ones in use lifted, ringed and ticked; the rest not
    const green = document.querySelector('[data-cover-colour="GREEN"] [data-little-passport]');
    expect(green.className).toContain('outline-atlas-gold');
    expect(green.querySelector('svg[stroke="currentColor"], svg')).toBeTruthy();
    expect(navy.className).not.toContain('outline-atlas-gold');
    expect(document.querySelector('[data-cover-lettering="SILVER"] [data-little-passport]').className).toContain('outline-atlas-gold');
    expect(gold.className).not.toContain('outline-atlas-gold');
  });

  it('waits while it saves, and says why it couldn’t', () => {
    render(<PassportCoverPicker value={null} plan={{ id: 'PREMIUM' }} onChange={() => {}} onLetteringChange={() => {}} busy error='Offline.' />);
    expect(swatch('GREEN').disabled).toBe(true);
    expect(letters('SILVER').disabled).toBe(true);
    expect(screen.getByRole('alert').textContent).toBe('Offline.');
  });
});
