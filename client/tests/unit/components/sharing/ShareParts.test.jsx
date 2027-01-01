import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import MakeOwnerDialog from '@/components/sharing/MakeOwnerDialog';
import RemoveAccessDialog from '@/components/sharing/RemoveAccessDialog';
import ShareAddPersonForm from '@/components/sharing/ShareAddPersonForm';
import ShareGeneralAccess from '@/components/sharing/ShareGeneralAccess';
import ShareFoldRow from '@/components/sharing/ShareFoldRow';
import ShareInviteRow from '@/components/sharing/ShareInviteRow';
import ShareMemberRow from '@/components/sharing/ShareMemberRow';
import SharePass from '@/components/sharing/SharePass';
import PersonDisc from '@/components/sharing/PersonDisc';
import { MAP_SHARE_ROLE_OPTIONS } from '@/utils/sharing/shareRoles';

const optionsOf = (select) => [...select.querySelectorAll('option')].map((o) => o.textContent);

describe('ShareAddPersonForm', () => {
  it('adds someone by email as a viewer, lower-cased, and clears the field', async () => {
    const onAdd = vi.fn().mockResolvedValue({});
    render(<ShareAddPersonForm onAdd={onAdd} />);
    // An envelope in the field, and "Invite" (21 Dec 2026, the design lab's boarding pass)
    const share = screen.getByText('Invite').closest('button');
    expect(share.disabled).toBe(true);
    expect(screen.getByLabelText('Email address').getAttribute('placeholder')).toBe('Their email address');
    expect(optionsOf(screen.getByLabelText('Role'))).toEqual(['Viewer', 'Editor']);
    fireEvent.change(screen.getByLabelText('Email address'), { target: { value: ' Jo@Example.com ' } });
    fireEvent.click(share);
    await waitFor(() => expect(onAdd).toHaveBeenCalledWith({ email: 'jo@example.com', role: 'VIEWER' }));
    await waitFor(() => expect(screen.getByLabelText('Email address').value).toBe(''));
  });

  it('keeps the address when the add is refused', async () => {
    const onAdd = vi.fn().mockRejectedValue(new Error('409'));
    render(<ShareAddPersonForm onAdd={onAdd} />);
    fireEvent.change(screen.getByLabelText('Email address'), { target: { value: 'jo@example.com' } });
    fireEvent.change(screen.getByLabelText('Role'), { target: { value: 'EDITOR' } });
    fireEvent.click(screen.getByText('Invite'));
    await waitFor(() => expect(onAdd).toHaveBeenCalledWith({ email: 'jo@example.com', role: 'EDITOR' }));
    expect(screen.getByLabelText('Email address').value).toBe('jo@example.com');
  });

  it('asks which traveller a co-owner is, the first free one to start with', async () => {
    const onAdd = vi.fn().mockResolvedValue({});
    const coOwner = { options: [{ value: 'tr1', label: 'Gigie' }, { value: 'tr2', label: 'Mia' }], room: 2 };
    render(<ShareAddPersonForm onAdd={onAdd} roleOptions={MAP_SHARE_ROLE_OPTIONS} coOwner={coOwner} />);
    expect(screen.queryByLabelText('Which traveller is this?')).toBeNull();
    fireEvent.change(screen.getByLabelText('Role'), { target: { value: 'CO_OWNER' } });
    const traveller = screen.getByLabelText('Which traveller is this?');
    expect(traveller.value).toBe('tr1');
    expect(screen.getByText(/A co-owner can change everything on this map/)).toBeTruthy();
    fireEvent.change(traveller, { target: { value: 'tr2' } });
    fireEvent.change(screen.getByLabelText('Email address'), { target: { value: 'mia@example.com' } });
    fireEvent.click(screen.getByText('Invite'));
    await waitFor(() => expect(onAdd).toHaveBeenCalledWith({ email: 'mia@example.com', role: 'CO_OWNER', travellerId: 'tr2' }));
  });

  it('says why there is no room for a co-owner, and won’t share', () => {
    const onAdd = vi.fn();
    render(<ShareAddPersonForm onAdd={onAdd} roleOptions={MAP_SHARE_ROLE_OPTIONS} coOwner={{ options: [{ value: 'tr1', label: 'Gigie' }], room: 0 }} />);
    fireEvent.change(screen.getByLabelText('Role'), { target: { value: 'CO_OWNER' } });
    fireEvent.change(screen.getByLabelText('Email address'), { target: { value: 'mia@example.com' } });
    expect(screen.getByText(/every traveller here has one, or the map has no room for another/).getAttribute('role')).toBe('status');
    expect(screen.getByText('Invite').closest('button').disabled).toBe(true);
  });
});

describe('ShareMemberRow', () => {
  const row = (member, props = {}) => {
    const handlers = { onChangeRole: vi.fn(), onRemove: vi.fn() };
    render(<ul><ShareMemberRow member={member} busy={false} {...handlers} {...props} /></ul>);
    return handlers;
  };
  const JO = { userId: 'u2', name: 'Jo', email: 'jo@example.com', role: 'EDITOR' };

  it('shows the name and address, changes the role and removes them', () => {
    const h = row(JO);
    // Their initials on a disc, for the eye
    expect(document.querySelector('[data-person-disc]').textContent).toBe('JO');
    expect(document.querySelector('[data-person-disc]').getAttribute('aria-hidden')).toBe('true');
    expect(screen.getByText('jo@example.com')).toBeTruthy();
    const role = screen.getByLabelText('Role for Jo');
    expect(role.value).toBe('EDITOR');
    // Becoming a co-owner needs a traveller: the add form's, never this dropdown's
    expect(optionsOf(role)).toEqual(['Viewer', 'Editor']);
    fireEvent.change(role, { target: { value: 'VIEWER' } });
    expect(h.onChangeRole).toHaveBeenCalledWith('VIEWER');
    fireEvent.click(screen.getByLabelText('Remove Jo'));
    expect(h.onRemove).toHaveBeenCalled();
    expect(screen.queryByText('Make owner')).toBeNull();
  });

  it('shows a co-owner’s traveller, locked for anyone but the owner', () => {
    row({ ...JO, role: 'CO_OWNER', travellerName: 'Gigie' }, { locked: true });
    expect(screen.getByText('Traveller: Gigie')).toBeTruthy();
    expect(screen.getByLabelText('Role for Jo').disabled).toBe(true);
    expect(optionsOf(screen.getByLabelText('Role for Jo'))).toContain('Co-owner');
    expect(screen.queryByLabelText('Remove Jo')).toBeNull();
  });

  // An editor manages sharing since 2 Jan 2027, but never a co-owner
  it('says a co-owner’s role in words, with no dropdown or bin, for an editor', () => {
    row({ ...JO, role: 'CO_OWNER', travellerName: 'Gigie' }, { locked: true, roleAsWords: true });
    expect(screen.getByText('Traveller: Gigie')).toBeTruthy();
    expect(document.querySelector('[data-member-role-words]').textContent).toBe('Co-owner');
    expect(screen.queryByLabelText('Role for Jo')).toBeNull();
    expect(screen.queryByLabelText('Remove Jo')).toBeNull();
    expect(document.querySelector('li select, li button')).toBeNull();
  });

  it('calls your own row “You”, whose bin means leaving', () => {
    const h = row(JO, { isYou: true });
    expect(screen.getByText('You')).toBeTruthy();
    expect(screen.getByLabelText('Role for Jo').disabled).toBe(true);
    fireEvent.click(screen.getByLabelText('Leave this map'));
    expect(h.onRemove).toHaveBeenCalled();
  });

  it('offers “Make owner” to a map’s owner', () => {
    const onMakeOwner = vi.fn();
    row(JO, { onMakeOwner });
    fireEvent.click(screen.getByLabelText('Make Jo the owner'));
    expect(onMakeOwner).toHaveBeenCalled();
  });

  it('switches everything off while busy', () => {
    row(JO, { busy: true, onMakeOwner: () => {} });
    expect(screen.getByLabelText('Role for Jo').disabled).toBe(true);
    expect(screen.getByLabelText('Remove Jo').disabled).toBe(true);
    expect(screen.getByLabelText('Make Jo the owner').disabled).toBe(true);
  });
});

describe('ShareInviteRow', () => {
  it('says who was invited as what, until when, and cancels it', () => {
    const onCancel = vi.fn();
    render(
      <ul>
        <ShareInviteRow invite={{ id: 'i1', email: 'new@example.com', role: 'CO_OWNER', travellerName: 'Gigie', expiresAt: '2026-12-01' }} onCancel={onCancel} />
      </ul>,
    );
    expect(screen.getByText('Invited as co-owner (Gigie), until 1 Dec 2026')).toBeTruthy();
    // An envelope in a dashed ring, not initials
    expect(document.querySelector('[data-person-disc]').getAttribute('data-person-disc')).toBe('invite');
    fireEvent.click(screen.getByLabelText('Cancel the invite to new@example.com'));
    expect(onCancel).toHaveBeenCalled();
  });

  it('has no bin when locked: a co-owner’s invite, to an editor (2 Jan 2027)', () => {
    render(
      <ul>
        <ShareInviteRow invite={{ id: 'i1', email: 'new@example.com', role: 'CO_OWNER', expiresAt: '2026-12-01' }} locked onCancel={() => {}} />
      </ul>,
    );
    expect(screen.getByText(/Invited as co-owner/)).toBeTruthy();
    expect(screen.queryByLabelText('Cancel the invite to new@example.com')).toBeNull();
    expect(document.querySelector('[data-access-invite] button')).toBeNull();
  });
});

describe('ShareGeneralAccess', () => {
  it('shows the link access with its hint, and changes it', () => {
    const onChange = vi.fn();
    const { rerender } = render(<ShareGeneralAccess value='RESTRICTED' onChange={onChange} />);
    // Named by what it asks, over the dropdown (21 Dec 2026, the design lab's boarding pass)
    expect(screen.getByText('Only people added here can open it.')).toBeTruthy();
    fireEvent.change(screen.getByLabelText('Who can open it'), { target: { value: 'ANYONE_WITH_LINK' } });
    expect(onChange).toHaveBeenCalledWith('ANYONE_WITH_LINK');
    rerender(<ShareGeneralAccess value='ANYONE_WITH_LINK' busy onChange={onChange} />);
    expect(screen.getByText('Anyone with the link can view it in their browser: no app or account needed.')).toBeTruthy();
    expect(screen.getByLabelText('Who can open it').disabled).toBe(true);
  });
});

// 17 Dec 2026, the user's design and choice: the share dialog's rows fold open under themselves,
// one at a time (the dialog keeps which: `open`, `onToggle`); slim tickets since 21 Dec 2026
describe('ShareFoldRow', () => {
  it('is a slim ticket: its icon stamped on the stub, behind a perforation punched at both ends while folded', () => {
    const { container, rerender } = render(
      <ShareFoldRow id='invite' icon={<svg data-test-icon='' />} title='Invite people' summary='By email' open={false} onToggle={() => {}} />,
    );
    const row = container.querySelector('[data-share-row]');
    expect(row.className).toContain('stub-ticket-slim');
    const stub = row.querySelector('[data-share-row-stub]');
    expect(stub.querySelector('[data-test-icon]')).toBeTruthy();
    expect(stub.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    // Open, the perforation runs into the dashed line over what it holds: its lower punch goes
    rerender(<ShareFoldRow id='invite' icon={<svg data-test-icon='' />} title='Invite people' summary='By email' open onToggle={() => {}} />);
    expect(stub.querySelectorAll('.stub-ticket-notch')).toHaveLength(1);
  });

  it('is a heading’s button with its icon, name, summary and arrow, folding what it holds as it’s told', () => {
    const onToggle = vi.fn();
    const { container, rerender } = render(
      <ShareFoldRow id='access' icon={<svg data-test-icon='' />} title='Manage access' summary='Owner · Restricted' open={false} onToggle={onToggle}>
        <p>Inside</p>
      </ShareFoldRow>,
    );
    const toggle = container.querySelector('h3 > button[data-share-row-toggle]');
    expect(toggle.textContent).toBe('Manage accessOwner · Restricted');
    // Its words can't be highlighted (17 Dec 2026, the user's wish)
    expect(toggle.className).toContain('select-none');
    expect(toggle.querySelector('[data-test-icon]').closest('[aria-hidden="true"]')).toBeTruthy();
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
    const body = document.getElementById(toggle.getAttribute('aria-controls'));
    expect(body.hidden).toBe(true);
    expect(body.textContent).toBe('Inside');
    expect(toggle.querySelector(':scope > svg').getAttribute('class')).not.toContain('rotate-180');
    // Named by its name alone, the section and its button, the summary the button's description
    // (a name with it made "Save" match "1 saved")
    expect(screen.getByRole('region', { name: 'Manage access' })).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Manage access' })).toBe(toggle);
    expect(document.getElementById(toggle.getAttribute('aria-describedby')).textContent).toBe('Owner · Restricted');

    fireEvent.click(toggle);
    expect(onToggle).toHaveBeenCalledWith('access');
    rerender(
      <ShareFoldRow id='access' icon={null} title='Manage access' open onToggle={onToggle}>
        <p>Inside</p>
      </ShareFoldRow>,
    );
    expect(toggle.getAttribute('aria-expanded')).toBe('true');
    expect(body.hidden).toBe(false);
    expect(toggle.querySelector(':scope > svg').getAttribute('class')).toContain('rotate-180');
    expect(container.querySelector('[data-share-row]').getAttribute('data-open')).toBe('true');
    expect(container.querySelector('[data-share-row-summary]')).toBeNull();
    expect(toggle.hasAttribute('aria-describedby')).toBe(false);
  });
});

describe('MakeOwnerDialog', () => {
  it('asks, staying on as an editor unless unticked', async () => {
    const onConfirm = vi.fn().mockResolvedValue();
    render(<MakeOwnerDialog member={{ name: 'Jo', email: 'jo@example.com' }} mapName='Our map' onConfirm={onConfirm} onClose={() => {}} />);
    expect(screen.getByText('Make Jo the owner?')).toBeTruthy();
    expect(screen.getByText(/Jo will own “Our map”/)).toBeTruthy();
    const stay = screen.getByLabelText('Stay on the map as an editor');
    expect(stay.checked).toBe(true);
    fireEvent.click(stay);
    expect(screen.getByText('You’ll lose access to the map unless they add you again.')).toBeTruthy();
    fireEvent.click(screen.getByText('Make owner'));
    await waitFor(() => expect(onConfirm).toHaveBeenCalledWith(false));
  });

  it('says why the handover was refused', async () => {
    const onConfirm = vi.fn().mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Jo must verify first.' }));
    render(<MakeOwnerDialog member={{ email: 'jo@example.com' }} mapName='Our map' onConfirm={onConfirm} onClose={() => {}} />);
    expect(screen.getByText('Make jo@example.com the owner?')).toBeTruthy();
    fireEvent.click(screen.getByText('Make owner'));
    expect(await screen.findByText('Jo must verify first.')).toBeTruthy();
  });

  it('cancels', () => {
    const onClose = vi.fn();
    render(<MakeOwnerDialog member={{ name: 'Jo' }} mapName='Our map' onConfirm={() => {}} onClose={onClose} />);
    fireEvent.click(screen.getByText('Cancel'));
    expect(onClose).toHaveBeenCalled();
  });
});

describe('RemoveAccessDialog', () => {
  it('asks before removing a member', async () => {
    const onConfirm = vi.fn().mockResolvedValue();
    render(<RemoveAccessDialog member={{ name: 'Jo' }} kind='map' name='Our map' onConfirm={onConfirm} onClose={() => {}} />);
    expect(screen.getByText('Remove Jo?')).toBeTruthy();
    expect(screen.getByText('Jo will no longer be able to open “Our map”. You can add them again at any time.')).toBeTruthy();
    expect(screen.getByText('Keep them')).toBeTruthy();
    fireEvent.click(screen.getByText('Remove'));
    await waitFor(() => expect(onConfirm).toHaveBeenCalled());
  });

  it('asks before cancelling an invite', () => {
    render(<RemoveAccessDialog invite={{ email: 'new@example.com' }} kind='trip' name='Rome' onConfirm={() => {}} onClose={() => {}} />);
    expect(screen.getByText('Cancel the invite?')).toBeTruthy();
    expect(screen.getByText(/The invite to new@example.com will stop working, so the link in their email won’t open this trip/)).toBeTruthy();
    expect(screen.getByText('Keep the invite')).toBeTruthy();
  });

  it('asks about leaving on your own row', () => {
    const onClose = vi.fn();
    render(<RemoveAccessDialog member={{ name: 'Me' }} leaving kind='map' name='Our map' onConfirm={() => {}} onClose={onClose} />);
    expect(screen.getByText('Leave this map?')).toBeTruthy();
    fireEvent.click(screen.getByText('Stay'));
    expect(onClose).toHaveBeenCalled();
  });

  it('says why it failed', async () => {
    render(<RemoveAccessDialog member={{ name: 'Jo' }} kind='map' name='Our map' onConfirm={() => Promise.reject(new Error('x'))} onClose={() => {}} />);
    fireEvent.click(screen.getByText('Remove'));
    expect(await screen.findByText('That change could not be saved.')).toBeTruthy();
  });
});

// 21 Dec 2026, the user's pick from the design lab ("easy use option 2"): the dialog's top as a
// boarding pass
describe('SharePass', () => {
  const PICTURE = { codes: ['FR', 'IT'], pins: [] };
  const FACTS = [
    { key: 'role', label: 'Role', value: 'Owner' },
    { key: 'people', label: 'People', value: 3 },
  ];

  it('is a ticket: its label, what it holds, its facts, and the picture on its stub', () => {
    const { container } = render(
      <SharePass picture={PICTURE} facts={FACTS}>
        <p>Who can open it</p>
      </SharePass>,
    );
    const pass = container.querySelector('[data-share-pass]');
    expect(pass.className).toContain('stub-ticket');
    expect(screen.getByText('Boarding pass · Sharing')).toBeTruthy();
    expect(screen.getByText('Who can open it')).toBeTruthy();
    const facts = [...container.querySelectorAll('[data-share-fact]')].map((f) => [f.querySelector('dt').textContent, f.querySelector('dd').textContent]);
    expect(facts).toEqual([
      ['Role', 'Owner'],
      ['People', '3'],
    ]);
    const stub = container.querySelector('[data-share-stub]');
    expect(stub.querySelector('[data-share-picture]').getAttribute('data-lit')).toBe('2');
    expect(stub.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    // No name said a second time: the title strip has it
    expect(container.querySelector('[data-share-name]')).toBeNull();
  });

  it('has no stub with no picture, and only the picture’s room as a placeholder', () => {
    const { container, rerender } = render(<SharePass facts={FACTS} />);
    expect(container.querySelector('[data-share-stub]')).toBeNull();
    rerender(<SharePass picture={{}} placeholder facts={[]} />);
    expect(container.querySelector('[data-share-stub]')).toBeTruthy();
    expect(container.querySelector('[data-share-picture]')).toBeNull();
    expect(container.querySelector('[data-share-facts]')).toBeNull();
  });
});

describe('PersonDisc', () => {
  it('shows initials, or an envelope for an invite, hidden from screen readers', () => {
    const { container, rerender } = render(<PersonDisc person={{ name: 'Priya Shah' }} />);
    const disc = container.querySelector('[data-person-disc]');
    expect(disc.textContent).toBe('PS');
    expect(disc.getAttribute('aria-hidden')).toBe('true');
    rerender(<PersonDisc invite />);
    expect(disc.getAttribute('data-person-disc')).toBe('invite');
    expect(disc.querySelector('svg')).toBeTruthy();
  });
});
