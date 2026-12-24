import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import WelcomeDialog from '@/components/map/WelcomeDialog';
import { SiteLookContext } from '@/components/site/siteLook';

const MAP = { id: 'map-1', name: 'Charlie & Alex’s travels', plan: { id: 'FREE' } };

const open = (map = MAP) => {
  const onClose = vi.fn();
  render(
    <SiteLookContext.Provider value='atlas'>
      <WelcomeDialog map={map} onClose={onClose} />
    </SiteLookContext.Provider>,
  );
  const dialog = screen.getByRole('dialog', { name: 'Welcome to My Planet View' });
  return { onClose, dialog, passport: dialog.querySelector('[data-welcome-passport]') };
};

// The welcome (19 Dec 2026, the user's wish and picture): "in our double border style and using
// our passport design"
describe('WelcomeDialog', () => {
  it('is the atlas card’s gold-edged dialog, named by its own heading, with the words of the user’s picture', () => {
    const { dialog } = open();
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(dialog.classList.contains('atlas-card')).toBe(true);
    const heading = document.getElementById(dialog.getAttribute('aria-labelledby'));
    expect(heading.tagName).toBe('H2');
    expect(heading.textContent).toBe('Welcome to My Planet View');
    // The only heading: no title strip, and the passport's own title is no heading here
    expect(dialog.querySelectorAll('h1, h2, h3')).toHaveLength(1);
    expect(dialog.textContent).toContain('Your travels. Your memories. Your world.');
    // The compass star between gold lines, drawn only
    expect(dialog.querySelector('[data-welcome-rule]').getAttribute('aria-hidden')).toBe('true');
  });

  it('shows the map’s own closed passport, in its plan’s cover, with the map’s name on it, hidden from screen readers', () => {
    const { passport } = open();
    expect(passport.getAttribute('aria-hidden')).toBe('true');
    expect(passport.getAttribute('data-welcome-passport')).toBe('FREE');
    expect(passport.querySelector('.passport-economy')).not.toBeNull();
    const cover = passport.querySelector('[data-cover]');
    expect(cover.getAttribute('data-cover')).toBe('FREE');
    expect(cover.textContent).toContain('Passport');
    expect(cover.textContent).toContain('Charlie & Alex’s travels');
    expect(cover.textContent).toContain('Economy');
    // Two stamped pages behind it, and a "Welcome aboard" postmark over its corner
    expect(passport.querySelectorAll('[data-welcome-page]')).toHaveLength(2);
    expect(passport.querySelector('[data-welcome-postmark]').textContent).toBe('WELCOMEABOARD');
    // Its outer ring stays thin: only the pages' postmarks got the thicker one (24 Dec 2026)
    expect(passport.querySelector('[data-welcome-postmark] [data-postmark-ring="outer"]').getAttribute('stroke-width')).toBe('5');
  });

  it('wears a paid plan’s cover, and the colour and lettering chosen for the map’s passport', () => {
    const { passport } = open({ ...MAP, plan: { id: 'REGULAR' }, passportColour: 'GREEN', passportLettering: 'GOLD' });
    expect(passport.getAttribute('data-welcome-passport')).toBe('REGULAR');
    const book = passport.querySelector('.passport-business');
    expect(book).not.toBeNull();
    expect(book.style.getPropertyValue('--board')).toBe('var(--cover-green)');
    expect(book.style.getPropertyValue('--foil')).toBe('var(--foil-gold)');
    expect(passport.querySelector('[data-cover]').textContent).toContain('Business Class');
  });

  it('a map with no plan in its reply (someone else’s) has Economy’s cover', () => {
    const { passport } = open({ id: 'map-2', name: 'Sam’s gap year' });
    expect(passport.getAttribute('data-welcome-passport')).toBe('FREE');
    expect(passport.querySelector('.passport-economy')).not.toBeNull();
  });

  it('closes with “Start exploring” or its close stamp', () => {
    const { onClose } = open();
    fireEvent.click(screen.getByRole('button', { name: 'Start exploring' }));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole('button', { name: 'Close' }));
    expect(onClose).toHaveBeenCalledTimes(2);
  });
});
