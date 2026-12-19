// The account page's index (components/account/AccountSectionNav.jsx; 19 Dec 2026, the user's
// wish: the page redesigned in the site's style, "but we dont want to go over the top")
import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import AccountSectionNav from '@/components/account/AccountSectionNav';
import AccountCard from '@/components/account/AccountCard';
import { ACCOUNT_SECTIONS } from '@/utils/account/accountSections';

// The index beside a card for each section, as the page lays them out
const page = (current = 'profile') =>
  render(
    <>
      <AccountSectionNav current={current} />
      {ACCOUNT_SECTIONS.map((section) => (
        <AccountCard key={section.id} id={section.id} title={section.title} danger={section.danger}>
          <p>{section.title}</p>
        </AccountCard>
      ))}
    </>,
  );

afterEach(() => vi.restoreAllMocks());

describe('AccountSectionNav', () => {
  it('lists every section under its group, each a link to its card with its icon', () => {
    const { container } = page();
    const nav = container.querySelector('nav[data-account-nav]');
    // The FAQ's "Browse topics" card (19 Dec 2026, the user's wish): a compass over its heading
    expect(nav.className).toContain('faq-card');
    expect(nav.getAttribute('aria-labelledby')).toBe('account-nav-title');
    expect(nav.querySelector('h2#account-nav-title').textContent).toBe('Account sections');
    expect([...nav.querySelectorAll('[data-account-nav-group]')].map((group) => group.querySelector('p').textContent)).toEqual([
      'You',
      'Membership',
      'Your travels',
      'Privacy',
    ]);
    const links = [...nav.querySelectorAll('a[data-account-nav-item]')];
    expect(links.map((link) => link.textContent)).toEqual(ACCOUNT_SECTIONS.map((section) => section.title));
    expect(links.map((link) => link.getAttribute('href'))).toEqual(ACCOUNT_SECTIONS.map((section) => `#account-${section.id}`));
    // Each a cream pill: its icon in a ring, its name and an arrow
    for (const link of links) {
      expect(link.className).toContain('faq-topic');
      expect(link.querySelector('.faq-topic-icon svg').getAttribute('aria-hidden')).toBe('true');
      expect(link.querySelectorAll('svg')).toHaveLength(2);
    }
    // Down the side from lg, staying in view
    expect(nav.className).toContain('lg:sticky');
    expect(nav.className).toContain('hidden');
    expect(nav.className).toContain('lg:grid');
  });

  it('marks the section being read, and only that one (burgundy: styles/faq.css)', () => {
    const { container } = page('plan');
    const marked = [...container.querySelectorAll('[aria-current="true"]')];
    expect(marked.map((link) => link.dataset.accountNavItem)).toEqual(['plan']);
    expect(marked[0].className).toContain('faq-topic');
    // Delete account's bin is red, but the burgundy's gold while it's the one being read
    expect(container.querySelector('[data-account-nav-item="delete"] svg').getAttribute('class')).toContain('text-(--danger-red)');
    const deleting = page('delete').container;
    expect(deleting.querySelector('[data-account-nav-item="delete"] svg').getAttribute('class') || '').not.toContain('danger');
  });

  it('takes you to a card and its heading, without changing the address', () => {
    const scrolled = vi.fn();
    Element.prototype.scrollIntoView = scrolled;
    const { container } = page();
    fireEvent.click(container.querySelector('[data-account-nav-item="gifts"]'));
    expect(scrolled).toHaveBeenCalledTimes(1);
    expect(scrolled.mock.instances[0].id).toBe('account-gifts');
    expect(document.activeElement.id).toBe('account-gifts-heading');
    expect(window.location.hash).toBe('');
  });

  it('is a "Go to" dropdown below lg, showing the section being read, which takes you to the one chosen', () => {
    const scrolled = vi.fn();
    Element.prototype.scrollIntoView = scrolled;
    const { container } = page('emails');
    const label = container.querySelector('label[data-account-go-to]');
    expect(label.className).toContain('lg:hidden');
    expect(label.textContent).toContain('Go to');
    const select = label.querySelector('select');
    expect(select.value).toBe('emails');
    expect([...select.querySelectorAll('option')].map((option) => option.textContent)).toEqual(ACCOUNT_SECTIONS.map((section) => section.title));
    fireEvent.change(select, { target: { value: 'data' } });
    expect(scrolled.mock.instances[0].id).toBe('account-data');
    expect(document.activeElement.id).toBe('account-data-heading');
  });
});
