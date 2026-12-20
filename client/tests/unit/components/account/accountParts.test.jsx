import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { AccountAlert, AccountFacts, AccountPart, AccountRow, PARTS, StatusStamp } from '@/components/account/accountParts';

// The account page's own parts (20 Dec 2026, the user's wish: its sections "lazily designed and dont
// match much of our theme from other pages"), drawn as the site's tickets are
describe('the account page’s parts', () => {
  it('a part: its heading over a quieter line, then what it holds', () => {
    const { container } = render(
      <AccountPart title='Change plan' note='Pick a class.' headingId='change-plan-heading'>
        <p>Body</p>
      </AccountPart>,
    );
    const heading = container.querySelector('h3');
    expect(heading.id).toBe('change-plan-heading');
    expect(heading.className).toContain('text-atlas-gold');
    expect(screen.getByText('Pick a class.').className).toContain('text-atlas-muted');
    expect(screen.getByText('Body')).toBeTruthy();
  });

  it('parts one under another have a dashed gold line between each two', () => {
    expect(PARTS).toContain('[&>*+*]:border-dashed');
    expect(PARTS).toContain('[&>*+*]:border-atlas-gold-muted/60');
  });

  it('facts are a boarding pass’s fields: a dashed box each, its gold label over its value; an empty one left out', () => {
    const { container } = render(
      <AccountFacts
        data-facts=''
        facts={[
          { key: 'class', term: 'Travel class', value: 'Business' },
          { key: 'none', term: 'Nothing', value: null },
          { key: 'how', term: 'Membership', value: 'Free', valueProps: { 'data-trial': 'PREMIUM' } },
        ]}
      />,
    );
    const list = container.querySelector('dl[data-facts]');
    const boxes = [...list.querySelectorAll('[data-account-fact]')];
    expect(boxes.map((box) => box.dataset.accountFact)).toEqual(['class', 'how']);
    expect(boxes[0].className).toContain('border-dashed');
    expect(boxes[0].querySelector('dt').className).toContain('uppercase');
    expect(boxes[0].querySelector('dd').textContent).toBe('Business');
    expect(boxes[1].querySelector('dd').getAttribute('data-trial')).toBe('PREMIUM');
    expect(render(<AccountFacts facts={[{ key: 'a', term: 'A', value: '' }]} />).container.innerHTML).toBe('');
  });

  it('a row: its heading and words on the left, its button on the right from sm', () => {
    const { container } = render(
      <AccountRow id='billing' title='Billing' headingId='manage-billing-heading' action={<button type='button'>Manage billing</button>}>
        <p>Your card.</p>
      </AccountRow>,
    );
    const row = container.querySelector('[data-account-row="billing"]');
    expect(row.className).toContain('sm:grid-cols-[minmax(0,1fr)_auto]');
    expect(row.querySelector('h3').id).toBe('manage-billing-heading');
    expect(row.lastElementChild.textContent).toBe('Manage billing');
  });

  it('a status is a small rubber stamp, green with a tick when good, gold otherwise', () => {
    const { container } = render(
      <>
        <StatusStamp good data-good=''>
          Verified
        </StatusStamp>
        <StatusStamp data-not=''>Not verified</StatusStamp>
      </>,
    );
    const good = container.querySelector('[data-good]');
    expect(good.textContent).toBe('Verified');
    expect(good.className).toContain('border-status-good');
    expect(good.className).toContain('-rotate-3');
    expect(good.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    const not = container.querySelector('[data-not]');
    expect(not.className).toContain('border-atlas-gold');
    expect(not.querySelector('svg')).toBeNull();
  });

  it('a form’s message is announced in a box, an error at once and news politely; nothing without one', () => {
    const { container, rerender } = render(<AccountAlert message='Too many tries.' />);
    const alert = container.querySelector('[data-account-alert]');
    expect(alert.getAttribute('role')).toBe('alert');
    expect(alert.getAttribute('aria-live')).toBe('assertive');
    expect(alert.className).toContain('tone-danger');
    expect(alert.getAttribute('tabindex')).toBe('-1');
    rerender(<AccountAlert message='Saved.' variant='success' />);
    expect(container.querySelector('[data-account-alert]').className).toContain('tone-good');
    expect(container.querySelector('[data-account-alert]').getAttribute('aria-live')).toBe('polite');
    rerender(<AccountAlert message='' />);
    expect(container.querySelector('[data-account-alert]')).toBeNull();
  });
});
