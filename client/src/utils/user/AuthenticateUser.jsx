import React, { useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
// Constants
import { LOGIN_PAGE_URL, HOME_PAGE_URL, MAP_PAGE_URL } from '../constants/routes';
// Auth
import { useAuth } from '../../auth/AuthContext';
import { hasRole, ROLES } from './permissions';
import { twoStepGate } from '../account/twoStep';
// Components
import LoadingScreen from '@/components/utils/LoadingScreen';
import StaffTwoStepNeeded from '@/components/admin/StaffTwoStepNeeded';

// Where sign-in sends you back to: the whole address, its query and hash too (back from
// Stripe at /account?billing=success, the waiting new map is made only with ?billing=;
// 19 Nov 2026, the audit)
const returnPath = (location) => `${location.pathname}${location.search}${location.hash}`;

// While the session is read: the page's frame, the site's bar over its empty ground, never a
// spinner page (21 Dec 2026, the user's wish: "all pages should just load and then have empty
// panels while we wait for content"; components/utils/LoadingScreen.jsx)
const WAITING = <LoadingScreen />;

// Normal auth guard (login returns you here). `waiting`: what shows while the session is read, the
// page's frame unless the page has a loading screen of its own (the map's stamps: App's map routes)
export function AuthenticateUser({ children, redirectPath = LOGIN_PAGE_URL, waiting = WAITING }) {
  const { user, loading, isAuthenticated } = useAuth();
  const location = useLocation();

  if (loading) return waiting;

  if (!isAuthenticated || !user) {
    return <Navigate to={redirectPath} replace state={{ from: returnPath(location) }} />;
  }

  return <>{children}</>;
}

// The sign-in and sign-up pages (16 Dec 2026, the user's report: signed in, both still showed
// their forms): someone already signed in goes on to their map, or back to the page that sent
// them (`state.from`), never seeing the form. Decided once per page, when it opens and the
// session has been read: signing in or up on the page itself then goes where the form sends it
// (sign-up to /welcome, an invite to its map or trip), never here. The page's frame until then
export function RedirectIfSignedIn({ children, redirectPath = MAP_PAGE_URL }) {
  const { user, loading, isAuthenticated } = useAuth();
  const { pathname, state } = useLocation();
  const [arrival, setArrival] = useState(null);

  // Keyed by the page: the router keeps this guard when moving between the two pages
  if (!loading && arrival?.pathname !== pathname) {
    setArrival({ pathname, signedIn: Boolean(isAuthenticated && user) });
  }

  if (arrival?.pathname !== pathname) return WAITING;
  if (arrival.signedIn) return <Navigate to={state?.from || redirectPath} replace />;
  return <>{children}</>;
}

// Admin guard
export function AuthenticateAdmin({ children, redirectPath = HOME_PAGE_URL }) {
  const { user, loading, isAuthenticated } = useAuth();
  const location = useLocation();

  if (loading) return WAITING;

  if (!isAuthenticated || !user) {
    return <Navigate to={LOGIN_PAGE_URL} replace state={{ from: returnPath(location) }} />;
  }

  // Admin or developer only
  if (!hasRole(user, ROLES.ADMIN, ROLES.DEVELOPER)) {
    return <Navigate to={redirectPath} replace />;
  }

  // ...signed in with two-step sign-in, as the server's admin routes need (31 Dec 2026, SEC-3)
  const gate = twoStepGate(user);
  if (gate) return <StaffTwoStepNeeded gate={gate} />;

  return <>{children}</>;
}

// Developer guard
export function AuthenticateDeveloper({ children, redirectPath = HOME_PAGE_URL }) {
  const { user, loading, isAuthenticated } = useAuth();
  const location = useLocation();

  if (loading) return WAITING;

  if (!isAuthenticated || !user) {
    return <Navigate to={LOGIN_PAGE_URL} replace state={{ from: returnPath(location) }} />;
  }

  if (!hasRole(user, ROLES.DEVELOPER)) {
    return <Navigate to={redirectPath} replace />;
  }

  const gate = twoStepGate(user);
  if (gate) return <StaffTwoStepNeeded gate={gate} />;

  return <>{children}</>;
}
