import React, { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import { useAuth } from '@/auth/AuthContext';
import { HOME_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';
import { getNavLinkItemsArray } from '@/utils/data/navData';
import { prefetchRoute } from '@/utils/navigation/prefetchRoute';
// The bar's look, scoped to [data-site-bar]
import '@/styles/siteBar.css';

// The page you're on sits in a soft gold pill: the link the address matches, or `current`
// whatever the address (the home page's draft at /dev/home draws Home as the page you're on).
// Sign Up is the bar's one call to action, a gold-edged pill (`sign-up`).
const linkClass =
  (path, current) =>
  ({ isActive }) =>
    [(isActive || path === current) && 'current', path === SIGN_UP_PAGE_URL && 'sign-up'].filter(Boolean).join(' ') || undefined;

// `end`: the link is the page you're on only at its own address, not the pages under it (the
// admin's Dashboard, /admin)
function SiteNavLink({ path, label, current, end = false, onChoose }) {
  const prefetch = () => prefetchRoute(path);
  return (
    <NavLink to={path} end={end} className={linkClass(path, current)} onMouseEnter={prefetch} onFocus={prefetch} onTouchStart={prefetch} onClick={onChoose}>
      {label}
    </NavLink>
  );
}

/**
 * The site's top bar in the atlas look (the home page's design; on every page in that look
 * since 3 Dec 2026, the login page first; slimmer the same day, the user's wish: no logo, the
 * name in small gold capitals, no underline): the name, then the site's real links (navData's,
 * as the main nav has them: the account's links signed in, Login and Sign Up signed out,
 * Admin's pages for admins) in a row on wide screens and behind a Menu button below 1200px.
 * `current` marks a link as the page you're on whatever the address.
 */
export default function SiteHeader({ current = null }) {
  const { user, logout } = useAuth();
  const items = getNavLinkItemsArray(user);
  const [open, setOpen] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const [logoutError, setLogoutError] = useState('');
  const close = () => setOpen(false);

  const handleLogout = async () => {
    if (loggingOut) return;
    setLoggingOut(true);
    setLogoutError('');
    const result = await logout();
    setLoggingOut(false);
    if (result.ok) close();
    else setLogoutError(result.error);
  };

  return (
    <header
      data-site-bar=''
      onKeyDown={(event) => {
        if (event.key === 'Escape' && open) {
          close();
          event.currentTarget.querySelector('.menu-toggle')?.focus();
        }
      }}
    >
      <a href='#main-content' className='skip-link'>
        Skip to main content
      </a>
      <Link to={HOME_PAGE_URL} className='wordmark' aria-label={`${CompanyName} homepage`}>
        My Planet View
      </Link>
      <button type='button' className='menu-toggle' aria-expanded={open} aria-controls='site-nav' onClick={() => setOpen((was) => !was)}>
        {open ? 'Close' : 'Menu'}
      </button>
      <nav id='site-nav' aria-label='Main' data-open={open || undefined}>
        <ul>
          {items.map(({ path, label, subpages }) =>
            subpages ? (
              <li key={label}>
                <details>
                  <summary>{label}</summary>
                  <ul>
                    {subpages.map((page) => (
                      <li key={page.path}>
                        <SiteNavLink path={page.path} label={page.label} current={current} end={page.end} onChoose={close} />
                      </li>
                    ))}
                  </ul>
                </details>
              </li>
            ) : (
              <li key={path}>
                <SiteNavLink path={path} label={label} current={current} onChoose={close} />
              </li>
            ),
          )}
          {user ? (
            <li>
              <button type='button' onClick={handleLogout} aria-busy={loggingOut} aria-label={`Log out ${user.email} from ${CompanyName}`}>
                {loggingOut ? 'Logging out…' : 'Logout'}
              </button>
            </li>
          ) : null}
        </ul>
        {logoutError ? (
          <p role='alert' className='nav-error'>
            {logoutError}
          </p>
        ) : null}
      </nav>
    </header>
  );
}
