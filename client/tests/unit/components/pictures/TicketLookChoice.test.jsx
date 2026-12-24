import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import TicketLookChoice from '@/components/pictures/TicketLookChoice';

describe('TicketLookChoice', () => {
  it('offers the three tickets as the site’s choice buttons, the chosen one burgundy', () => {
    const { container } = render(<TicketLookChoice value='cream' onChange={vi.fn()} />);
    const options = [...container.querySelectorAll('[data-ticket-look-option]')];
    expect(options.map((o) => o.textContent)).toEqual(['Navy', 'Cream', 'Admit one']);
    expect(options.map((o) => o.className.includes('btn-poster'))).toEqual([false, true, false]);
    expect(options.map((o) => o.className.includes('btn-paper'))).toEqual([true, false, true]);
    expect(screen.getByLabelText('Cream').checked).toBe(true);
    expect(container.querySelector('legend').textContent).toBe('Ticket');
  });

  it('says which was chosen', () => {
    const onChange = vi.fn();
    render(<TicketLookChoice value='navy' onChange={onChange} legend='Stories’ ticket' />);
    fireEvent.click(screen.getByLabelText('Admit one'));
    expect(onChange).toHaveBeenCalledWith('window');
  });
});
