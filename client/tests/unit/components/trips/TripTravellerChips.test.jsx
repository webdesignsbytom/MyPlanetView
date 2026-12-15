import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import TripTravellerChips from '@/components/trips/TripTravellerChips';

const TRAVELLERS = [
  { id: 'a', name: 'Charlie' },
  { id: 'b', name: 'Alex' },
  { id: 'c', name: 'Mia' },
];

describe('TripTravellerChips', () => {
  it('draws nothing when the map has no travellers', () => {
    const { container } = render(<TripTravellerChips travellers={[]} selectedIds={[]} onChange={vi.fn()} />);
    expect(container.innerHTML).toBe('');
  });

  // The trip's header (15 Dec 2026, the user's wish: on one row, not two)
  it('puts its name and tags on one row when inline, the legend read out alone', () => {
    const { container } = render(<TripTravellerChips travellers={TRAVELLERS} selectedIds={['a']} legend='Who went' inline />);
    const set = container.querySelector('fieldset');
    expect(set.className).toContain('grid-cols-[auto_minmax(0,1fr)]');
    expect(set.querySelector('legend').className).toContain('sr-only');
    const shown = set.querySelector('[data-traveller-chips-label]');
    expect(shown.textContent).toBe('Who went');
    expect(shown.getAttribute('aria-hidden')).toBe('true');
    // Not inline: no second copy of the words
    const plain = render(<TripTravellerChips travellers={TRAVELLERS} selectedIds={['a']} />);
    expect(plain.container.querySelector('[data-traveller-chips-label]')).toBeNull();
  });

  it('has a toggle per traveller, pressed when chosen, under its legend', () => {
    const { container } = render(<TripTravellerChips travellers={TRAVELLERS} selectedIds={['b']} onChange={vi.fn()} />);
    expect(container.querySelector('legend').textContent).toBe('Who’s going');
    const buttons = container.querySelectorAll('button');
    expect(buttons.length).toBe(3);
    expect(screen.getByText('Charlie').closest('button').getAttribute('aria-pressed')).toBe('false');
    expect(screen.getByText('Alex').closest('button').getAttribute('aria-pressed')).toBe('true');
  });

  // 9 Dec 2026, the user's reports: the square paper tag was the old look's, and a gold-filled
  // pill an ugly gold button
  it('draws each as the form’s fields do, a tick on the chosen and a plus on the rest', () => {
    render(<TripTravellerChips travellers={TRAVELLERS} selectedIds={['b']} onChange={vi.fn()} />);
    const on = screen.getByText('Alex').closest('button');
    const off = screen.getByText('Charlie').closest('button');
    expect(on.getAttribute('data-traveller-chip')).toBe('on');
    expect(off.getAttribute('data-traveller-chip')).toBe('off');
    for (const chip of [on, off]) {
      expect(chip.className).toContain('rounded-md');
      expect(chip.className).not.toContain('paper-aged');
      expect(chip.className).not.toContain('shadow-paper');
      expect(chip.className).not.toContain('bg-atlas-gold');
      expect(chip.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    }
    expect(on.className).toContain('border-atlas-gold bg-atlas-field text-atlas-cream');
    expect(off.className).not.toContain('bg-atlas-field ');
    expect(on.textContent).toBe('Alex');
  });

  it('adds a traveller who is not chosen, and takes off one who is', () => {
    const onChange = vi.fn();
    render(<TripTravellerChips travellers={TRAVELLERS} selectedIds={['b']} onChange={onChange} />);
    fireEvent.click(screen.getByText('Mia'));
    expect(onChange).toHaveBeenLastCalledWith(['b', 'c']);
    fireEvent.click(screen.getByText('Alex'));
    expect(onChange).toHaveBeenLastCalledWith([]);
  });

  it('is read-only without onChange: only the chosen travellers show, as tags', () => {
    const { container } = render(<TripTravellerChips travellers={TRAVELLERS} selectedIds={['a', 'c']} />);
    expect(container.querySelectorAll('button').length).toBe(0);
    expect(screen.getByText('Charlie').tagName).toBe('SPAN');
    expect(screen.getByText('Charlie').className).toContain('rounded-md');
    expect(screen.getByText('Charlie').className).toContain('bg-atlas-field');
    expect(screen.getByText('Mia')).toBeTruthy();
    expect(screen.queryByText('Alex')).toBeNull();
  });

  it('disables the toggles while saving, and takes its own legend', () => {
    const { container } = render(
      <TripTravellerChips travellers={TRAVELLERS} selectedIds={[]} onChange={vi.fn()} disabled legend='Who it’s about' />,
    );
    expect(container.querySelector('legend').textContent).toBe('Who it’s about');
    expect([...container.querySelectorAll('button')].every((b) => b.disabled)).toBe(true);
  });
});
