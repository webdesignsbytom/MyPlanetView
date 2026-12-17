import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import AdminStatusFilter from '@/components/admin/AdminStatusFilter';

// 17 Dec 2026, the user's report from a phone: "Reports is terrible", the status buttons squeezed
// into one row were circles with their words spilling out. Now a dropdown on a phone, the site's
// blue buttons with the chosen one burgundy from sm, as many to a row as fit.
const CHOICES = [
  { id: 'ALL', label: 'All', count: 3 },
  { id: 'NEW', label: 'New', count: 1 },
  { id: 'IN_PROGRESS', label: 'In progress', count: 2 },
];

const draw = (props = {}) => {
  const onChange = vi.fn();
  const view = render(<AdminStatusFilter id='f' choices={CHOICES} value='NEW' onChange={onChange} mark='test-filter' {...props} />);
  return { ...view, onChange };
};

describe('AdminStatusFilter', () => {
  it('is the site’s dropdown on a phone, each choice with its count', () => {
    const { onChange } = draw();
    const select = screen.getByLabelText('Show');
    expect(select.tagName).toBe('SELECT');
    expect(select.closest('.sm\\:hidden')).not.toBeNull();
    expect([...select.options].map((o) => o.textContent)).toEqual(['All (3)', 'New (1)', 'In progress (2)']);
    expect(select.value).toBe('NEW');
    fireEvent.change(select, { target: { value: 'IN_PROGRESS' } });
    expect(onChange).toHaveBeenCalledWith('IN_PROGRESS');
  });

  // The closed box keeps a copy of the chosen option (<selectedcontent>), which kept "New (0)"
  // from before the counts came in: the dropdown is drawn again when a count changes
  it('draws its dropdown again when the counts change', () => {
    const { rerender } = draw();
    const before = screen.getByLabelText('Show');
    rerender(<AdminStatusFilter id='f' choices={CHOICES} value='NEW' onChange={() => {}} mark='test-filter' />);
    expect(screen.getByLabelText('Show')).toBe(before);
    rerender(<AdminStatusFilter id='f' choices={CHOICES.map((c) => ({ ...c, count: c.count + 1 }))} value='NEW' onChange={() => {}} mark='test-filter' />);
    const after = screen.getByLabelText('Show');
    expect(after).not.toBe(before);
    expect(after.options[1].textContent).toBe('New (2)');
  });

  it('is a row of buttons from sm, blue with the chosen one burgundy, that wraps instead of squeezing', () => {
    const { container, onChange } = draw();
    const fieldset = container.querySelector('fieldset');
    expect(fieldset.className).toContain('hidden');
    expect(fieldset.className).toContain('sm:grid');
    const buttons = [...container.querySelectorAll('[data-test-filter]')];
    expect(buttons.map((b) => b.textContent)).toEqual(['All (3)', 'New (1)', 'In progress (2)']);
    expect(buttons.map((b) => b.getAttribute('aria-pressed'))).toEqual(['false', 'true', 'false']);
    expect(buttons[1].className).toContain('btn-poster');
    expect(buttons[0].className).toContain('btn-paper');
    expect(buttons[0].className).not.toContain('btn-poster');
    const row = buttons[0].parentElement;
    expect(row.className).not.toContain('grid-row-wrap');
    expect(row.className).toContain('auto-fill');
    fireEvent.click(buttons[0]);
    expect(onChange).toHaveBeenCalledWith('ALL');
  });
});
