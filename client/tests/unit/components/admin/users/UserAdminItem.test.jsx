import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import UserAdminItem from '@/components/admin/users/UserAdminItem';

const ROLE_OPTIONS = [
  { value: 'USER', label: 'User' },
  { value: 'ADMIN', label: 'Admin' },
];
const SAM = { id: 'u1', name: 'Sam Carter', email: 'sam@example.com', role: 'user', isActive: true, emailVerified: true, createdAt: '2026-11-01T12:00:00Z' };

const item = (props = {}) => {
  const handlers = { onSaveRole: vi.fn(), onDeactivate: vi.fn(), onReactivate: vi.fn(), onDelete: vi.fn(), onPlans: vi.fn(), onResetTwoStep: vi.fn() };
  const view = render(<UserAdminItem user={SAM} roleOptions={ROLE_OPTIONS} lockedReason={null} busy={false} {...handlers} {...props} />);
  return { ...view, ...handlers, button: (label) => view.container.querySelector(`[aria-label="${label}"]`) };
};

describe('UserAdminItem', () => {
  it('shows who they are, when they joined and where they stand', () => {
    const { container } = item();
    const article = container.querySelector('article');
    expect(article.getAttribute('aria-labelledby')).toBe('user-heading-u1');
    expect(article.getAttribute('aria-busy')).toBe('false');
    expect(container.querySelector('#user-heading-u1').textContent).toBe('Sam Carter');
    expect(article.textContent).toContain('sam@example.com');
    // The site's own date words, not the browser's (for Americans 11/01/2026)
    expect(article.textContent).toContain('Joined: 1 Nov 2026');
    // The role in capitals, whatever case it came in
    expect(screen.getByText('USER')).toBeTruthy();
    expect(screen.getByText('Active')).toBeTruthy();
    expect(screen.getByText('Email verified')).toBeTruthy();
  });

  it('marks a deactivated, unverified account with no name', () => {
    const { container } = item({ user: { ...SAM, name: '', isActive: false, emailVerified: false, createdAt: null } });
    expect(container.querySelector('#user-heading-u1').textContent).toBe('—');
    expect(screen.getByText('Deactivated')).toBeTruthy();
    expect(screen.getByText('Email not verified')).toBeTruthy();
    expect(container.textContent).toContain('Joined: —');
    // Deactivated before the 30 days began (1 Jan 2027): no date, so it is kept
    expect(container.querySelector('[data-user-deleted-on]')).toBeNull();
  });

  it('says when a deactivated account is deleted unless they sign in, and nothing once it is back', () => {
    const { container, rerender } = item({ user: { ...SAM, isActive: false, deactivatedAt: '2027-01-01T09:30:00Z' } });
    expect(container.querySelector('[data-user-deleted-on]').textContent).toBe('Deleted on 31 Jan 2027 unless they sign in');
    rerender(
      <UserAdminItem
        user={{ ...SAM, deactivatedAt: null }}
        roleOptions={ROLE_OPTIONS}
        lockedReason={null}
        busy={false}
        onSaveRole={vi.fn()}
        onDeactivate={vi.fn()}
        onReactivate={vi.fn()}
        onDelete={vi.fn()}
        onPlans={vi.fn()}
        onResetTwoStep={vi.fn()}
      />,
    );
    expect(container.querySelector('[data-user-deleted-on]')).toBeNull();
  });

  it('saves a role only once it has changed', () => {
    const { button, onSaveRole } = item();
    const save = button('Save role for Sam Carter');
    expect(save.disabled).toBe(true);
    fireEvent.change(screen.getByLabelText('Role'), { target: { value: 'ADMIN' } });
    expect(save.disabled).toBe(false);
    fireEvent.click(save);
    expect(onSaveRole).toHaveBeenCalledWith(SAM, 'ADMIN');
  });

  it('offers Deactivate for an active account, as a delete button', () => {
    const { button, onDeactivate } = item();
    expect(button('Deactivate Sam Carter').className).toContain('btn-danger');
    expect(button('Reactivate Sam Carter')).toBeNull();
    fireEvent.click(button('Deactivate Sam Carter'));
    expect(onDeactivate).toHaveBeenCalledWith(SAM);
  });

  it('offers Reactivate for a deactivated one', () => {
    const user = { ...SAM, isActive: false };
    const { button, onReactivate } = item({ user });
    expect(button('Deactivate Sam Carter')).toBeNull();
    fireEvent.click(button('Reactivate Sam Carter'));
    expect(onReactivate).toHaveBeenCalledWith(user);
  });

  it('opens their memberships when it can, and names buttons by address without a name', () => {
    const user = { ...SAM, name: null };
    const { button, onPlans } = item({ user });
    fireEvent.click(button('Membership for sam@example.com'));
    expect(onPlans).toHaveBeenCalledWith(user);
  });

  it('has no Membership button without onPlans', () => {
    const { button } = item({ onPlans: undefined });
    expect(button('Membership for Sam Carter')).toBeNull();
  });

  // 17 Dec 2026, the user's wish: "dont need the fancy site close x in the admin pages"
  it('deletes with a plain red Delete button, never a close stamp', () => {
    const { button, onDelete, container } = item();
    const del = button('Delete user Sam Carter');
    expect(del.textContent).toBe('Delete');
    expect(del.className).toContain('btn-danger');
    // The close stamp is drawn tilted (CloseStamp's -rotate-12)
    expect(container.querySelector('[class*="-rotate-12"]')).toBeNull();
    fireEvent.click(del);
    expect(onDelete).toHaveBeenCalledWith(SAM);
  });

  // 17 Dec 2026, the user's report: the members list was "ugly and bad design" on a phone
  it('puts the role beside the name, the tags on wrapping lines, and Save beside the role', () => {
    const { container, button } = item();
    const header = container.querySelector('header');
    expect(header.querySelector('[data-user-role]').textContent).toBe('USER');
    expect(header.textContent).toContain('sam@example.com');
    // No dashed slip of paper: the admin pages' plain row
    const article = container.querySelector('article');
    expect(article.className).toContain('bg-atlas-raised');
    expect(article.className).not.toContain('border-dashed');
    // The tags are inline blocks that wrap, not a grid that squeezes them
    const tags = screen.getByText('Active').parentElement;
    expect(tags.className).toContain('leading-7');
    expect(screen.getByText('Active').className).toContain('inline-block');
    // The role's select and its Save share a row
    const roleRow = screen.getByLabelText('Role').parentElement;
    expect(roleRow.contains(button('Save role for Sam Carter'))).toBe(true);
    // Membership on a row of its own on a phone, then Deactivate and Delete side by side
    const actions = container.querySelector('[data-user-actions]');
    expect([...actions.querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Membership', 'Deactivate', 'Delete']);
    expect(button('Membership for Sam Carter').className).toContain('col-span-2');
  });

  it('locks every control and says why when the row can’t be changed', () => {
    const { button, container } = item({ lockedReason: 'Only a developer can manage developer accounts.' });
    expect(screen.getByLabelText('Role').disabled).toBe(true);
    ['Save role for Sam Carter', 'Deactivate Sam Carter', 'Membership for Sam Carter', 'Delete user Sam Carter'].forEach((label) =>
      expect(button(label).disabled).toBe(true),
    );
    expect(container.querySelector('#user-note-u1').textContent).toBe('Only a developer can manage developer accounts.');
  });

  it('links the locked note to the role select', () => {
    item({ lockedReason: 'This is your account — manage it from your account page.' });
    expect(screen.getByLabelText('Role').getAttribute('aria-describedby')).toBe('user-note-u1');
  });

  it('locks its controls while busy', () => {
    const { button, container } = item({ busy: true });
    expect(container.querySelector('article').getAttribute('aria-busy')).toBe('true');
    expect(screen.getByLabelText('Role').disabled).toBe(true);
    expect(button('Deactivate Sam Carter').disabled).toBe(true);
    expect(button('Delete user Sam Carter').disabled).toBe(true);
    expect(container.querySelector('#user-note-u1')).toBeNull();
  });
});

describe('UserAdminItem: two-step sign-in (31 Dec 2026)', () => {
  const tag = (container) => container.querySelector('[data-user-two-step]');

  it('tags a member with it on, and offers a reset for a lost app', () => {
    const { container, button, onResetTwoStep } = item({ user: { ...SAM, twoFactorEnabled: true } });
    expect(tag(container).dataset.userTwoStep).toBe('on');
    expect(tag(container).textContent).toBe('Two-step on');
    fireEvent.click(button('Reset two-step sign-in for Sam Carter'));
    expect(onResetTwoStep).toHaveBeenCalledWith(expect.objectContaining({ id: 'u1' }));
  });

  it('says nothing of it for a member with it off, and offers no reset', () => {
    const { container, button } = item();
    expect(tag(container)).toBeNull();
    expect(button('Reset two-step sign-in for Sam Carter')).toBeNull();
  });

  it('warns when a staff account has it off, as the admin pages need it', () => {
    const { container } = item({ user: { ...SAM, role: 'ADMIN', twoFactorEnabled: false } });
    expect(tag(container).dataset.userTwoStep).toBe('off');
    expect(tag(container).textContent).toBe('Two-step off');
  });

  it('keeps the reset shut on a locked row', () => {
    const { button } = item({ user: { ...SAM, role: 'ADMIN', twoFactorEnabled: true }, lockedReason: 'Only a developer can manage admin accounts.' });
    expect(button('Reset two-step sign-in for Sam Carter').disabled).toBe(true);
  });
});
