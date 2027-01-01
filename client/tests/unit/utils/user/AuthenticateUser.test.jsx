import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { act, render, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useNavigate } from 'react-router-dom';
import { AuthContext } from '@/auth/AuthContext';
import {
  AuthenticateAdmin,
  AuthenticateDeveloper,
  AuthenticateUser,
  RedirectIfSignedIn,
} from '@/utils/user/AuthenticateUser';
import { HOME_PAGE_URL, LOGIN_PAGE_URL, MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { authValue, elsewhere, renderPage, signedIn } from '../../pages/renderPage';

const Secret = () => <p data-secret>The secret page</p>;
const secret = () => document.querySelector('[data-secret]');
// Staff signed in with their two-step code, as the admin pages need (31 Dec 2026, SEC-3)
const WITH_CODE = { twoFactorEnabled: true, twoFactorVerified: true };
const panel = () => document.querySelector('[data-staff-two-step]');
// While the session is read: the page's frame, the site's bar over the empty page, and only a
// status for screen readers (21 Dec 2026, the user's wish: no loading page, no spinner)
const expectFrame = () => {
  const frame = document.querySelector('[data-page-frame]');
  expect(frame).toBeTruthy();
  expect(frame.querySelector('#site-nav, header')).toBeTruthy();
  expect(frame.querySelector('svg.animate-spin, [data-spinner]')).toBeNull();
  const status = frame.querySelector('[role="status"]');
  expect(status.textContent).toBe('Loading the page…');
  expect(status.className).toContain('sr-only');
};

const guard = (Guard, { auth, at = '/account?billing=success#plan', props = {} } = {}) =>
  renderPage(
    <Guard {...props}>
      <Secret />
    </Guard>,
    { path: at.split(/[?#]/)[0], at, auth },
  );

describe('AuthenticateUser', () => {
  it('shows the page’s frame, not the page or a spinner, while the session is still being read', () => {
    guard(AuthenticateUser, { auth: authValue({ loading: true }) });
    expect(secret()).toBeNull();
    expectFrame();
    expect(elsewhere()).toBeNull();
  });

  it('shows the page’s own loading screen instead, when given one (the map’s stamps)', () => {
    guard(AuthenticateUser, { auth: authValue({ loading: true }), props: { waiting: <p data-own-loading>Stamps</p> } });
    expect(secret()).toBeNull();
    expect(document.querySelector('[data-own-loading]')).toBeTruthy();
    expect(document.querySelector('[data-page-frame]')).toBeNull();
    expect(elsewhere()).toBeNull();
  });

  it('shows the page, not its loading screen, once signed in', () => {
    guard(AuthenticateUser, { auth: signedIn(), props: { waiting: <p data-own-loading>Stamps</p> } });
    expect(secret()).toBeTruthy();
    expect(document.querySelector('[data-own-loading]')).toBeNull();
  });

  it('sends a signed-out visitor to sign in, carrying the whole address back', () => {
    guard(AuthenticateUser, { auth: authValue() });
    expect(secret()).toBeNull();
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(LOGIN_PAGE_URL);
    expect(elsewhere().getAttribute('data-from')).toBe('/account?billing=success#plan');
  });

  it('counts a session with no user as signed out', () => {
    guard(AuthenticateUser, { auth: authValue({ isAuthenticated: true, user: null }) });
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(LOGIN_PAGE_URL);
  });

  it('goes to its own redirect path when given one', () => {
    guard(AuthenticateUser, { auth: authValue(), props: { redirectPath: '/sign-up' } });
    expect(elsewhere().getAttribute('data-elsewhere')).toBe('/sign-up');
    expect(elsewhere().getAttribute('data-from')).toBe('/account?billing=success#plan');
  });

  it('shows the page to anyone signed in, whatever their role', () => {
    guard(AuthenticateUser, { auth: signedIn() });
    expect(secret().textContent).toBe('The secret page');
    expect(elsewhere()).toBeNull();
  });
});

describe('RedirectIfSignedIn', () => {
  const Form = () => <p data-form>The form</p>;
  const form = () => document.querySelector('[data-form]');

  const onLogin = (auth) => guard(RedirectIfSignedIn, { auth, at: LOGIN_PAGE_URL });

  it('shows the page’s frame, not the form, while the session is still being read', () => {
    renderPage(
      <RedirectIfSignedIn>
        <Form />
      </RedirectIfSignedIn>,
      { path: LOGIN_PAGE_URL, auth: authValue({ loading: true }) },
    );
    expect(form()).toBeNull();
    expectFrame();
    expect(elsewhere()).toBeNull();
  });

  it('shows the form to someone signed out', () => {
    onLogin(authValue());
    expect(secret()).toBeTruthy();
    expect(elsewhere()).toBeNull();
  });

  it('counts a session with no user as signed out', () => {
    onLogin(authValue({ isAuthenticated: true, user: null }));
    expect(secret()).toBeTruthy();
  });

  it('sends someone signed in on to their map, without the form', () => {
    onLogin(signedIn());
    expect(secret()).toBeNull();
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(MAP_PAGE_URL);
  });

  it('sends them back to the page that sent them there, when one did', () => {
    renderPage(
      <RedirectIfSignedIn>
        <Form />
      </RedirectIfSignedIn>,
      { path: SIGN_UP_PAGE_URL, at: { pathname: SIGN_UP_PAGE_URL, state: { from: '/gifts?bought=1' } }, auth: signedIn() },
    );
    expect(form()).toBeNull();
    expect(elsewhere().getAttribute('data-elsewhere')).toBe('/gifts?bought=1');
  });

  // The page's own sign-in or sign-up then goes where its form sends it (sign-up to /welcome)
  describe('once the page is open', () => {
    let moveTo;
    function Mover() {
      moveTo = useNavigate();
      return null;
    }
    const tree = (auth) => (
      <AuthContext.Provider value={auth}>
        <MemoryRouter initialEntries={[LOGIN_PAGE_URL]}>
          <Mover />
          <Routes>
            {[LOGIN_PAGE_URL, SIGN_UP_PAGE_URL].map((path) => (
              <Route
                key={path}
                path={path}
                element={
                  <RedirectIfSignedIn>
                    <p data-form>{path}</p>
                  </RedirectIfSignedIn>
                }
              />
            ))}
            <Route path='*' element={<p data-elsewhere>Elsewhere</p>} />
          </Routes>
        </MemoryRouter>
      </AuthContext.Provider>
    );

    it('stays put while the form signs in or up (the session read again, then signed in)', () => {
      const { rerender } = render(tree(authValue()));
      expect(form().textContent).toBe(LOGIN_PAGE_URL);
      // The form's own refresh: loading again, then signed in
      rerender(tree(authValue({ loading: true })));
      expect(form()).toBeTruthy();
      expect(document.querySelector('[data-page-frame]')).toBeNull();
      rerender(tree(signedIn()));
      expect(form()).toBeTruthy();
      expect(elsewhere()).toBeNull();
    });

    it('decides again for each page: signed out from sign-in to sign-up shows that form', () => {
      render(tree(authValue()));
      act(() => moveTo(SIGN_UP_PAGE_URL));
      expect(form().textContent).toBe(SIGN_UP_PAGE_URL);
    });

    it('and a signed-in visit to the other page sends them on', () => {
      const { rerender } = render(tree(authValue()));
      rerender(tree(signedIn()));
      act(() => moveTo(SIGN_UP_PAGE_URL));
      expect(form()).toBeNull();
      expect(elsewhere()).toBeTruthy();
    });
  });
});

describe('AuthenticateAdmin', () => {
  const at = '/admin/users?page=2';

  it('waits for the session with the page’s frame', () => {
    guard(AuthenticateAdmin, { at, auth: authValue({ loading: true }) });
    expect(secret()).toBeNull();
    expectFrame();
  });

  it('sends a signed-out visitor to sign in with state.from', () => {
    guard(AuthenticateAdmin, { at, auth: authValue() });
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(LOGIN_PAGE_URL);
    expect(elsewhere().getAttribute('data-from')).toBe(at);
  });

  it('sends an ordinary user home, with no way back', () => {
    guard(AuthenticateAdmin, { at, auth: signedIn({ role: 'USER' }) });
    expect(secret()).toBeNull();
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(HOME_PAGE_URL);
    expect(elsewhere().getAttribute('data-from')).toBe('');
  });

  it('lets admins and developers in, signed in with their two-step code', () => {
    guard(AuthenticateAdmin, { at, auth: signedIn({ role: 'ADMIN', ...WITH_CODE }) });
    expect(secret()).toBeTruthy();
    expect(panel()).toBeNull();
  });

  it('lets a developer in too', () => {
    guard(AuthenticateAdmin, { at, auth: signedIn({ role: 'DEVELOPER', ...WITH_CODE }) });
    expect(secret()).toBeTruthy();
  });

  it('shows staff without two-step sign-in why, with the way to set it up, never the page', () => {
    guard(AuthenticateAdmin, { at, auth: signedIn({ role: 'ADMIN', twoFactorEnabled: false }) });
    expect(secret()).toBeNull();
    expect(panel().dataset.staffTwoStep).toBe('setup');
    // A page of its own: one main, one h1
    expect(document.querySelectorAll('main#main-content')).toHaveLength(1);
    expect([...document.querySelectorAll('h1')].map((h) => h.textContent)).toEqual(['Two-step sign-in needed']);
    expect(panel().querySelector('a[href="/account#account-two-step-heading"]').textContent).toBe('Set up two-step sign-in');
  });

  // 2 Jan 2027, the browser test run's finding 46: the tab showed only the address
  it('gives the page a tab title of its own, as every page has, and keeps it out of search', async () => {
    guard(AuthenticateAdmin, { at, auth: signedIn({ role: 'ADMIN', twoFactorEnabled: false }) });
    await waitFor(() => expect(document.title).toBe('Two-step sign-in needed | My Planet View'));
    expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toMatch(/^noindex,nofollow/);
  });

  it('titles the sign-in-again page by its heading too', async () => {
    guard(AuthenticateAdmin, { at, auth: signedIn({ role: 'ADMIN', twoFactorEnabled: true, twoFactorVerified: false }) });
    await waitFor(() => expect(document.title).toBe('Sign in again with your code | My Planet View'));
  });

  it('tells staff whose sign-in used no code to sign in again, and signs them out', () => {
    const auth = signedIn({ role: 'DEVELOPER', twoFactorEnabled: true, twoFactorVerified: false });
    auth.logout = vi.fn(async () => ({ ok: true }));
    guard(AuthenticateAdmin, { at, auth });
    expect(secret()).toBeNull();
    expect(panel().dataset.staffTwoStep).toBe('signInAgain');
    expect(document.querySelector('h1').textContent).toBe('Sign in again with your code');
    act(() => panel().querySelector('nav button').click());
    expect(auth.logout).toHaveBeenCalledTimes(1);
  });

  it('a user with no role at all is sent away', () => {
    guard(AuthenticateAdmin, { at, auth: signedIn({ role: undefined }) });
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(HOME_PAGE_URL);
  });
});

describe('AuthenticateDeveloper', () => {
  const at = '/admin/events';

  it('waits for the session with the page’s frame', () => {
    guard(AuthenticateDeveloper, { at, auth: authValue({ loading: true }) });
    expectFrame();
    expect(secret()).toBeNull();
  });

  it('sends a signed-out visitor to sign in with state.from', () => {
    guard(AuthenticateDeveloper, { at, auth: authValue() });
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(LOGIN_PAGE_URL);
    expect(elsewhere().getAttribute('data-from')).toBe(at);
  });

  it('sends an admin who is not a developer home', () => {
    guard(AuthenticateDeveloper, { at, auth: signedIn({ role: 'ADMIN' }) });
    expect(secret()).toBeNull();
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(HOME_PAGE_URL);
  });

  it('goes to its own redirect path when given one', () => {
    guard(AuthenticateDeveloper, { at, auth: signedIn(), props: { redirectPath: '/account' } });
    expect(elsewhere().getAttribute('data-elsewhere')).toBe('/account');
  });

  it('lets a developer in, signed in with their two-step code', () => {
    guard(AuthenticateDeveloper, { at, auth: signedIn({ role: 'DEVELOPER', ...WITH_CODE }) });
    expect(secret()).toBeTruthy();
  });

  it('shows a developer without two-step sign-in the way to set it up, with its tab title', async () => {
    guard(AuthenticateDeveloper, { at, auth: signedIn({ role: 'DEVELOPER' }) });
    expect(secret()).toBeNull();
    expect(panel().dataset.staffTwoStep).toBe('setup');
    await waitFor(() => expect(document.title).toBe('Two-step sign-in needed | My Planet View'));
  });
});
