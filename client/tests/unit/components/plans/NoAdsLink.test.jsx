// "No ads with Business" under a travel ad (components/plans/NoAdsLink.jsx; 9 Dec 2026, the
// user's yes): the upgrade dialog for the account's own plan, for someone signed in where the
// dialog's host is on the page; nothing for anyone else.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import NoAdsLink from '@/components/plans/NoAdsLink';
import { AuthContext } from '@/auth/AuthContext';
import { UpgradeDialogContext, UpgradeMapContext } from '@/hooks/useUpgradeDialog';

const SAM = { id: 'u1', name: 'Sam' };
const MAP = { mapPlan: 'REGULAR', tier: 'PLAN', isOwner: false, ownerName: 'Charlie' };

function renderLink({ user = SAM, show = vi.fn(), map = null, ...props } = {}) {
  render(
    <AuthContext.Provider value={{ user }}>
      <UpgradeDialogContext.Provider value={show}>
        <UpgradeMapContext.Provider value={map}>
          <NoAdsLink {...props} />
        </UpgradeMapContext.Provider>
      </UpgradeDialogContext.Provider>
    </AuthContext.Provider>,
  );
  return show;
}

describe('NoAdsLink', () => {
  it('opens the upgrade dialog for the account’s own plan, whoever’s map it is', () => {
    const show = renderLink({ map: MAP });
    const button = screen.getByRole('button', { name: 'No ads with Business' });
    expect(button.hasAttribute('data-no-ads')).toBe(true);
    fireEvent.click(button);
    expect(show).toHaveBeenCalledWith(expect.objectContaining({ limit: 'ads', account: true }));
  });

  it('does what it’s given first (the slideshow closes itself)', () => {
    const order = [];
    const show = vi.fn(() => order.push('dialog'));
    renderLink({ show, beforeOpen: () => order.push('close') });
    fireEvent.click(screen.getByRole('button', { name: 'No ads with Business' }));
    expect(order).toEqual(['close', 'dialog']);
  });

  it('shows nothing signed out, or where there is no dialog to open', () => {
    renderLink({ user: null });
    expect(screen.queryByRole('button')).toBeNull();
    renderLink({ show: null });
    expect(screen.queryByRole('button')).toBeNull();
  });

  it('shows nothing outside the site’s sign-in (a preview, a test without it)', () => {
    const { container } = render(<NoAdsLink />);
    expect(container.innerHTML).toBe('');
  });
});
