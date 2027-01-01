import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { render } from '@testing-library/react';
import AccountPageMainContainer from '@/components/account/AccountPageMainContainer';

// Every section has its own tests: here each is a stand-in naming itself
const { stub } = vi.hoisted(() => ({ stub: (name) => ({ default: () => <p data-section={name} /> }) }));
vi.mock('@/components/account/AccountProfileSection', () => stub('profile'));
vi.mock('@/components/account/AccountPlanSection', () => stub('plan'));
vi.mock('@/components/account/AccountGiftsSection', () => stub('gifts'));
vi.mock('@/components/account/AccountPostcardsSection', () => stub('postcards'));
vi.mock('@/components/account/AccountReferralSection', () => stub('referral'));
vi.mock('@/components/account/AccountImportSection', () => stub('import'));
vi.mock('@/components/account/AccountEmailsSection', () => stub('emails'));
vi.mock('@/components/account/AccountEmailSection', () => stub('email'));
vi.mock('@/components/forms/ChangePasswordForm', () => stub('password'));
vi.mock('@/components/account/AccountSessionsSection', () => stub('sessions'));
vi.mock('@/components/account/AccountTwoStepSection', () => stub('two-step'));
vi.mock('@/components/account/AccountDataSection', () => stub('data'));
vi.mock('@/components/account/AccountDeleteSection', () => stub('delete'));

describe('AccountPageMainContainer', () => {
  // 19 Dec 2026, the user's wish: the page redesigned, its cards grouped as its index lists them
  it('lays out every section in its own named card, in its group’s order, the delete card in red', () => {
    const { container } = render(<AccountPageMainContainer />);
    const cards = [...container.querySelectorAll('[data-account-cards] > section')];
    expect(cards.map((card) => [card.id, card.getAttribute('aria-labelledby'), card.querySelector('h2').textContent, card.querySelector('[data-section]').dataset.section])).toEqual([
      ['account-profile', 'account-profile-heading', 'Profile', 'profile'],
      ['account-email', 'account-email-heading', 'Email', 'email'],
      ['account-password', 'account-password-heading', 'Password', 'password'],
      ['account-two-step', 'account-two-step-heading', 'Two-step sign-in', 'two-step'],
      ['account-sessions', 'account-sessions-heading', 'Devices', 'sessions'],
      ['account-plan', 'account-plan-heading', 'Your plan', 'plan'],
      ['account-gifts', 'account-gifts-heading', 'Gifts', 'gifts'],
      ['account-invite', 'account-invite-heading', 'Invite a friend', 'referral'],
      ['account-postcards', 'account-postcards-heading', 'Postcards you sent', 'postcards'],
      ['account-import', 'account-import-heading', 'Bring your travels', 'import'],
      ['account-emails', 'account-emails-heading', 'Emails we send', 'emails'],
      ['account-data', 'account-data-heading', 'Your data', 'data'],
      ['account-delete', 'account-delete-heading', 'Delete account', 'delete'],
    ]);
    // the plan card is where "Upgrade to First Class" links (/account#account-plan-heading)
    expect(document.getElementById('account-plan-heading')).toBeTruthy();
    expect(cards.at(-1).className).toContain('paper-danger');
    expect(cards[0].className).not.toContain('paper-danger');
    // Each headed by its group and a line saying what it's for (20 Dec 2026)
    expect(cards.map((card) => card.querySelector('[data-account-kicker]').textContent)).toEqual([
      'Your', 'Your', 'Your', 'Your', 'Your', 'Membership', 'Membership', 'Membership', 'Your travels', 'Your travels', 'Privacy', 'Privacy', 'Privacy',
    ]);
    expect(cards[5].querySelector('[data-account-blurb]').textContent).toBe('Your travel class, your maps and how you pay.');
    expect(cards[3].querySelector('[data-account-blurb]').textContent).toBe('A code from an app on your phone each time you sign in.');
  });
});
