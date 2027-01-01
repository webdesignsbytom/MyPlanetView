import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import GoToCountryDialog from '@/components/map/GoToCountryDialog';
import ShortcutsDialog from '@/components/map/ShortcutsDialog';

// The map's / key and ? key (13 Dec 2026, the user's idea)

const open = (props = {}) => {
  const onGo = vi.fn();
  const onClose = vi.fn();
  const result = render(<GoToCountryDialog onGo={onGo} onClose={onClose} {...props} />);
  const box = screen.getByLabelText('Country or its code');
  const options = () => [...document.querySelectorAll('[data-go-to-option]')].map((li) => li.getAttribute('data-go-to-option'));
  const type = (text) => fireEvent.change(box, { target: { value: text } });
  const submit = () => fireEvent.submit(document.querySelector('form[data-go-to-country]'));
  return { ...result, onGo, onClose, box, options, type, submit };
};

describe('GoToCountryDialog', () => {
  it('is a modal dialog named for it, its box focused, a combobox with no list yet', () => {
    const { box } = open();
    const dialog = document.querySelector('[role="dialog"]');
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(document.getElementById(dialog.getAttribute('aria-labelledby')).textContent).toBe('Go to a country');
    expect(document.activeElement).toBe(box);
    expect(box.getAttribute('role')).toBe('combobox');
    expect(box.getAttribute('aria-expanded')).toBe('false');
    expect(document.getElementById(box.getAttribute('aria-controls')).hidden).toBe(true);
  });

  it('lists the places a code or a name could be, and Enter opens the best', () => {
    const { type, options, submit, onGo, box } = open();
    type('fr');
    expect(options()[0]).toBe('FR');
    expect(box.getAttribute('aria-expanded')).toBe('true');
    // A country's own code beside it
    expect(document.querySelector('[data-go-to-option="FR"]').textContent).toBe('FranceFR');
    submit();
    expect(onGo).toHaveBeenCalledWith('FR');
  });

  it('opens the one the arrow keys mark, or one pressed', () => {
    const { type, box, submit, onGo, options } = open();
    type('ch');
    const list = options();
    fireEvent.keyDown(box, { key: 'ArrowDown' });
    fireEvent.keyDown(box, { key: 'ArrowDown' });
    expect(box.getAttribute('aria-activedescendant')).toContain(list[1]);
    expect(document.querySelector(`[data-go-to-option="${list[1]}"]`).getAttribute('aria-selected')).toBe('true');
    submit();
    expect(onGo).toHaveBeenLastCalledWith(list[1]);
    fireEvent.click(document.querySelector(`[data-go-to-option="${list[2]}"]`));
    expect(onGo).toHaveBeenLastCalledWith(list[2]);
  });

  it('shows the UK’s nations on a map that splits it, never the site’s own codes', () => {
    const { type, options } = open({ splitUk: true });
    type('uk');
    expect(options().slice(0, 4)).toEqual(['XE', 'XC', 'XW', 'XI']);
    expect(document.querySelector('[data-go-to-option="XE"]').textContent).toBe('England');
  });

  it('says so when nothing matches, and opens nothing', () => {
    const { type, submit, onGo } = open();
    submit();
    expect(screen.getByRole('alert').textContent).toBe('Type a country’s name or code first.');
    type('nowhere at all');
    submit();
    expect(screen.getByRole('alert').textContent).toBe('No country by that name or code.');
    expect(onGo).not.toHaveBeenCalled();
  });

  it('closes with Escape', () => {
    const { onClose } = open();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalled();
  });
});

describe('ShortcutsDialog', () => {
  it('is the table of keys, leaving out what this viewer can’t use', () => {
    render(<ShortcutsDialog hidden={['switcher', 'fullscreen']} onClose={() => {}} />);
    const dialog = document.querySelector('[role="dialog"]');
    expect(document.getElementById(dialog.getAttribute('aria-labelledby')).textContent).toBe('Keyboard shortcuts');
    expect(dialog.querySelector('[data-shortcuts-dialog] p').textContent).toMatch(/turn them off in Settings, under Help/);
    expect(dialog.querySelector('[data-shortcut="photos"]')).not.toBeNull();
    expect(dialog.querySelector('[data-shortcut="switcher"]')).toBeNull();
    expect(dialog.querySelector('[data-shortcut="fullscreen"]')).toBeNull();
    expect(dialog.querySelector('[data-shortcut="move"]')).not.toBeNull();
  });

  // Something to focus in its scrolling body, so the keyboard can scroll it on a short screen
  it('closes with "Got it" at its foot', () => {
    const onClose = vi.fn();
    render(<ShortcutsDialog onClose={onClose} />);
    const gotIt = [...document.querySelectorAll('[data-shortcuts-dialog] button')].find((b) => b.textContent === 'Got it');
    expect(gotIt).toBeDefined();
    fireEvent.click(gotIt);
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  // 2 Jan 2027, the browser test run's finding 40: a visitor has no Settings to turn them off in
  it('sends a visitor to no Settings', () => {
    render(<ShortcutsDialog settings={false} onClose={() => {}} />);
    expect(document.querySelector('[data-shortcuts-dialog] p').textContent).toBe('Press a key on its own while you’re not typing in a box.');
  });
});
