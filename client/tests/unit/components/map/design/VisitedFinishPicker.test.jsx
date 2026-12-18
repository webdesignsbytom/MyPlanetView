// The metallic finishes beside the visited colour (src/components/map/design/VisitedFinishPicker.jsx;
// 25 Nov 2026, the user's wish: "a few options next to the colour selector ... gold silver bronze";
// "Metallic finish" since Settings' redesign, 18 Dec 2026)
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import VisitedFinishPicker from '@/components/map/design/VisitedFinishPicker';
import { VISITED_FINISHES } from '@/utils/map/mapDesign';

describe('VisitedFinishPicker', () => {
  it('offers gold, silver and bronze in a named group, each with a piece of its metal', () => {
    const { container } = render(<VisitedFinishPicker id='f' onChange={vi.fn()} />);
    const group = container.querySelector('[role="group"]');
    expect(document.getElementById(group.getAttribute('aria-labelledby')).textContent).toBe('Metallic finish');
    const buttons = [...group.querySelectorAll('button')];
    expect(buttons.map((b) => b.querySelector('[data-finish-name] > span:not([aria-hidden])').textContent)).toEqual(['Gold', 'Silver', 'Bronze']);
    expect(buttons.map((b) => screen.getByRole('button', { name: b.querySelector('[data-finish-name] > span:not([aria-hidden])').textContent }))).toEqual(buttons);
    expect(buttons.map((b) => b.getAttribute('aria-pressed'))).toEqual(['false', 'false', 'false']);
    // The swatch is the metal's own picture
    buttons.forEach((button, i) => {
      const swatch = button.querySelector('[data-finish-swatch]');
      expect(swatch.getAttribute('aria-hidden')).toBe('true');
      expect(swatch.style.backgroundImage).toContain(VISITED_FINISHES[i].texture);
    });
  });

  it('chooses one, presses it, and goes back to the colour when it’s pressed again', () => {
    const onChange = vi.fn();
    const { rerender } = render(<VisitedFinishPicker id='f' onChange={onChange} />);
    const button = (name) => screen.getByRole('button', { name });
    fireEvent.click(button('Gold'));
    expect(onChange).toHaveBeenLastCalledWith('GOLD');
    rerender(<VisitedFinishPicker id='f' value='GOLD' onChange={onChange} />);
    expect(button('Gold').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(button('Silver'));
    expect(onChange).toHaveBeenLastCalledWith('SILVER');
    fireEvent.click(button('Gold'));
    expect(onChange).toHaveBeenLastCalledWith(null);
  });
  // 19 Dec 2026, the user's reports: Gold's ring ran past the part's edge and the row moved for it;
  // "Bronze" ran out of a narrow part
  it('keeps room for the ring and the bold name, and drops to a second line rather than run out', () => {
    const { container, rerender } = render(<VisitedFinishPicker id='f' onChange={vi.fn()} />);
    // The name over the metals, never beside them
    expect(container.querySelector('[data-visited-finish-picker]').className).not.toMatch(/grid-cols/);
    // A column each, as wide as its button at the least, as many to a line as fit
    const row = container.querySelector('[data-finish-row]');
    expect(row.className).toContain('grid-cols-[repeat(auto-fill,minmax(6.25rem,1fr))]');
    // Each name as wide as it is in bold, chosen or not (a hidden bold copy under it)
    container.querySelectorAll('[data-finish-name]').forEach((name) => {
      const [bold, shown] = name.children;
      expect(bold.getAttribute('aria-hidden')).toBe('true');
      expect(bold.className).toContain('invisible');
      expect(bold.className).toContain('font-semibold');
      expect(bold.textContent).toBe(shown.textContent);
    });
    const frames = () => [...container.querySelectorAll('[data-finish-frame]')];
    expect(frames()).toHaveLength(3);
    const before = frames().map((frame) => frame.className.replace(/border-(transparent|atlas-gold-bright)/, ''));
    frames().forEach((frame) => {
      expect(frame.className).toContain('h-10 w-10');
      expect(frame.className).toContain('border-transparent');
      // The ring is the frame's own border, never a ring drawn outside it
      expect(frame.querySelector('[data-finish-swatch]').className).not.toMatch(/\bring-/);
    });
    rerender(<VisitedFinishPicker id='f' value='GOLD' onChange={vi.fn()} />);
    expect(frames()[0].className).toContain('border-atlas-gold-bright');
    expect(frames()[1].className).toContain('border-transparent');
    expect(frames().map((frame) => frame.className.replace(/border-(transparent|atlas-gold-bright)/, ''))).toEqual(before);
  });
});
