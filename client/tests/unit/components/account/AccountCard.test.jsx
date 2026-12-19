import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import AccountCard from '@/components/account/AccountCard';
import AccountImportSection from '@/components/account/AccountImportSection';
import AccountPageHeader from '@/components/account/AccountPageHeader';
import { AuthContext } from '@/auth/AuthContext';

describe('AccountCard', () => {
  it('is a section named by its title, with the body inside', () => {
    const { container } = render(
      <AccountCard id='plan' title='Your plan'>
        <p>Body text</p>
      </AccountCard>,
    );
    const section = container.querySelector('section');
    // The index's target, and the heading other pages link to (/account#account-plan-heading)
    expect(section.id).toBe('account-plan');
    expect(section.getAttribute('aria-labelledby')).toBe('account-plan-heading');
    const heading = container.querySelector('#account-plan-heading');
    expect(heading.tagName).toBe('H2');
    expect(heading.textContent).toBe('Your plan');
    // Focusable, so a jump from the index lands on it; room above it when jumped to
    expect(heading.getAttribute('tabindex')).toBe('-1');
    expect(section.className).toContain('scroll-mt-6');
    expect(section.textContent).toContain('Body text');
    expect(section.className).not.toContain('paper-danger');
  });

  // 19 Dec 2026, the user's wish: the account page in the site's style, not over the top
  it('rings its icon in gold beside its title, the delete card’s in the delete button’s red', () => {
    const { container } = render(
      <AccountCard id='plan' title='Your plan'>
        <p>Body</p>
      </AccountCard>,
    );
    const icon = container.querySelector('[data-section-icon]');
    expect(icon.getAttribute('aria-hidden')).toBe('true');
    expect(icon.querySelector('svg')).toBeTruthy();
    expect(icon.className).toContain('border-atlas-gold');
    expect(icon.nextElementSibling.querySelector('h2').id).toBe('account-plan-heading');
    const danger = render(
      <AccountCard id='delete' title='Delete account' danger>
        <p>Gone</p>
      </AccountCard>,
    );
    expect(danger.container.querySelector('[data-section-icon]').className).toContain('border-(--danger-red)');
  });

  // 20 Dec 2026, the user's wish: "all the headers of the sections should be a lighter blue like
  // the others are", as a country's ticket is headed
  it('is headed on the lighter paper: its group over its title, a line under it, a gold rule below', () => {
    const { container } = render(
      <AccountCard id='plan' title='Your plan' kicker='Membership' blurb='Your travel class, your maps and how you pay.'>
        <p>Body</p>
      </AccountCard>,
    );
    const strip = container.querySelector('[data-account-header-strip]');
    expect(strip.className).toContain('paper-aged');
    expect(strip.querySelector('[data-account-kicker]').textContent).toBe('Membership');
    const blurb = strip.querySelector('[data-account-blurb]');
    expect(blurb.textContent).toBe('Your travel class, your maps and how you pay.');
    // The card is named by its title alone and described by its line
    const section = container.querySelector('section');
    expect(section.getAttribute('aria-labelledby')).toBe('account-plan-heading');
    expect(section.getAttribute('aria-describedby')).toBe(blurb.id);
    expect(strip.nextElementSibling.className).toContain('atlas-rule');
  });

  it('has no kicker or line when given none', () => {
    const { container } = render(
      <AccountCard id='gifts' title='Gifts'>
        <p>Body</p>
      </AccountCard>,
    );
    expect(container.querySelector('[data-account-kicker]')).toBeNull();
    expect(container.querySelector('[data-account-blurb]')).toBeNull();
    expect(container.querySelector('section').hasAttribute('aria-describedby')).toBe(false);
  });

  it('is edged in deep red when it is the danger card', () => {
    const { container } = render(
      <AccountCard id='delete' title='Delete account' danger>
        <p>Gone</p>
      </AccountCard>,
    );
    expect(container.querySelector('section').className).toContain('paper-danger');
  });
});

describe('AccountImportSection', () => {
  it('links to the import page', () => {
    render(
      <MemoryRouter>
        <AccountImportSection />
      </MemoryRouter>,
    );
    const link = screen.getByText('Bring your travels from Polarsteps');
    expect(link.tagName).toBe('A');
    expect(link.getAttribute('href')).toBe('/import');
    expect(screen.getByText(/Your download is read on your own device/)).toBeTruthy();
  });
});

describe('AccountPageHeader', () => {
  it('is the page’s one h1, with the signed-in address under it', () => {
    const { container } = render(
      <AuthContext.Provider value={{ user: { email: 'sam@example.com' } }}>
        <AccountPageHeader />
      </AuthContext.Provider>,
    );
    const h1s = container.querySelectorAll('h1');
    expect(h1s.length).toBe(1);
    expect(h1s[0].id).toBe('account-title');
    expect(h1s[0].textContent).toBe('Your account');
    expect(container.querySelector('#account-subtitle').textContent).toBe('Signed in as sam@example.com');
    // On the page's own paper (19 Dec 2026): the kicker, the swash, no card or stamp
    expect(screen.getByText('Passport office')).toBeTruthy();
    const header = container.querySelector('header[data-account-header]');
    expect(header.className).toContain('text-ground-ink');
    expect(header.querySelector('[data-gold-swash]')).toBeTruthy();
    expect(header.querySelector('[data-atlas-card]')).toBeNull();
    expect(screen.queryByText('Approved')).toBeNull();
  });
});
