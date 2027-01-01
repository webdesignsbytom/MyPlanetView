// The home page's note after an account is deleted (the browser test run's finding 55)
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import { MemoryRouter, useLocation } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import AccountDeletedNote from '@/components/home/AccountDeletedNote';
import { SiteLookContext } from '@/components/site/siteLook';

let routeState;
function StateProbe() {
  routeState = useLocation().state;
  return null;
}

const at = (state) => ({ pathname: '/', state });
const page = (state) => (
  // In the home page's atlas look, as HomeView gives it
  <SiteLookContext.Provider value='atlas'>
    <MemoryRouter initialEntries={[at(state)]}>
      <AccountDeletedNote />
      <StateProbe />
    </MemoryRouter>
  </SiteLookContext.Provider>
);

describe('AccountDeletedNote', () => {
  it('says the account was deleted, just after the delete', async () => {
    const { container } = render(page({ accountDeleted: true }));
    await waitFor(() => expect(screen.getByText(/Your account has been deleted/)).toBeTruthy());
    const note = container.querySelector('[role="status"]');
    expect(note.textContent).toContain('you’re signed out');
    // On the home top's navy, in a card with its own lettering
    expect(container.querySelector('[data-account-deleted-note]').className).toContain('atlas-band');
    expect(note.className).toContain('atlas-card');
    expect(note.querySelector('[data-page-note-icon]')).toBeTruthy();
  });

  it('takes the state off the address, so a reload shows no note', async () => {
    render(page({ accountDeleted: true }));
    await waitFor(() => expect(routeState).toBeNull());
    expect(screen.getByText(/Your account has been deleted/)).toBeTruthy();
  });

  it('shows nothing on an ordinary visit', () => {
    const { container } = render(page(null));
    expect(container.querySelector('[data-account-deleted-note]')).toBeNull();
    const other = render(page({ from: '/map' }));
    expect(other.container.querySelector('[data-account-deleted-note]')).toBeNull();
  });

  it('draws nothing on its first render, as the pre-rendered page has none', () => {
    expect(renderToString(page({ accountDeleted: true }))).toBe('');
  });
});
