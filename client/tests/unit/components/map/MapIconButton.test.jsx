import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import MapIconButton from '@/components/map/MapIconButton';

// A round button with an icon alone (15 Dec 2026, the user's wishes: a country ticket's "Add
// photos" and its note's pen; a moment's edit and delete)
describe('MapIconButton', () => {
  const icon = <svg data-icon='' aria-hidden='true' />;

  it('is a round button named by its label, for screen readers and in its tooltip', () => {
    const onClick = vi.fn();
    render(<MapIconButton label='Add photos' onClick={onClick} data-add-photos=''>{icon}</MapIconButton>);
    const button = screen.getByLabelText('Add photos');
    expect(button.getAttribute('title')).toBe('Add photos');
    expect(button.getAttribute('type')).toBe('button');
    expect(button.hasAttribute('data-add-photos')).toBe(true);
    expect(button.className).toContain('rounded-full');
    expect(button.className).toContain('size-9');
    fireEvent.click(button);
    expect(onClick).toHaveBeenCalled();
  });

  // 19 Dec 2026: a country ticket's "Country guide" on a phone held upright
  it('is a link to one of the site’s pages with `to`, in the same tab', () => {
    render(
      <MemoryRouter>
        <MapIconButton quiet label='Country guide' to='/travel/europe/france' data-country-guide=''>
          {icon}
        </MapIconButton>
      </MemoryRouter>,
    );
    const link = screen.getByLabelText('Country guide');
    expect(link.tagName).toBe('A');
    expect(link.getAttribute('href')).toBe('/travel/europe/france');
    expect(link.hasAttribute('target')).toBe(false);
    expect(link.getAttribute('title')).toBe('Country guide');
    expect(link.className).toContain('btn-paper');
    expect(link.hasAttribute('data-country-guide')).toBe(true);
  });

  // Not mapActionClass: its side padding, set twice on one element, left the icon no room
  it('has no side padding of its own, so the icon fits the circle', () => {
    render(<MapIconButton label='Notes'>{icon}</MapIconButton>);
    const { className } = screen.getByLabelText('Notes');
    expect(className).toContain('[--btn-pad-x:0]');
    expect(className).not.toMatch(/--btn-pad-x:(?!0\])/);
  });

  it('is the burgundy by default, the blue when quiet, and the red when it deletes', () => {
    const { rerender } = render(<MapIconButton label='A'>{icon}</MapIconButton>);
    expect(screen.getByLabelText('A').className).toContain('btn-poster');
    rerender(<MapIconButton quiet label='A'>{icon}</MapIconButton>);
    expect(screen.getByLabelText('A').className).toContain('btn-paper');
    rerender(<MapIconButton danger quiet label='A'>{icon}</MapIconButton>);
    expect(screen.getByLabelText('A').className).toContain('btn-danger');
  });

  it('is a link drawn the same with an address (the photo viewer’s download)', () => {
    render(<MapIconButton quiet href='/o.jpg' label='Download original'>{icon}</MapIconButton>);
    const link = screen.getByLabelText('Download original');
    expect(link.tagName).toBe('A');
    expect(link.getAttribute('href')).toBe('/o.jpg');
    expect(link.getAttribute('target')).toBe('_blank');
    expect(link.getAttribute('rel')).toBe('noreferrer');
    expect(link.getAttribute('title')).toBe('Download original');
    expect(link.className).toContain('btn-paper');
    expect(link.className).toContain('rounded-full');
  });

  // 17 Dec 2026, the user's report: the photo viewer's "Download original" only opened the photo
  it('with `download` saves the file where it is, never in a new tab', () => {
    render(<MapIconButton quiet href='/o.jpg' download='' label='Download original'>{icon}</MapIconButton>);
    const link = screen.getByLabelText('Download original');
    expect(link.tagName).toBe('A');
    expect(link.getAttribute('download')).toBe('');
    expect(link.hasAttribute('target')).toBe(false);
  });

  it('comes smaller for a list item’s buttons, and waits while busy', () => {
    render(<MapIconButton small busy label='Delete'>{icon}</MapIconButton>);
    const button = screen.getByLabelText('Delete');
    expect(button.className).toContain('size-8');
    expect(button.disabled).toBe(true);
    expect(button.getAttribute('aria-busy')).toBe('true');
  });

  it('says whether the part it shows is open', () => {
    render(<MapIconButton label='Notes' expanded controls='notes-form'>{icon}</MapIconButton>);
    const button = screen.getByLabelText('Notes');
    expect(button.getAttribute('aria-expanded')).toBe('true');
    expect(button.getAttribute('aria-controls')).toBe('notes-form');
  });
});
