import React, { useState, useSyncExternalStore } from 'react';
import { Link, NavLink } from 'react-router-dom';
import { useAuth } from '@/auth/AuthContext';
import {
  ABOUT_PAGE_URL,
  ACCOUNT_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  CHALLENGES_PAGE_URL,
  CONTACT_PAGE_URL,
  FAQ_PAGE_URL,
  HOME_PAGE_URL,
  LOGIN_PAGE_URL,
  MAP_PAGE_URL,
  PASSPORT_PAGE_URL,
  PRICING_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  SIGN_UP_PAGE_URL,
} from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';
import { COUNTRIES_SECTION } from '@/utils/countries/countryRoutes';
import { getNavLinkItemsArray } from '@/utils/data/navData';
import { challengeNewsAtBuild, challengeNewsNow, subscribeChallengeNews } from '@/utils/challenges/challengeNews';
import {
  BARS_ICON,
  BOOK_OPEN_ICON,
  CHEVRON_RIGHT_ICON,
  CLIPBOARD_CHECK_ICON,
  ENVELOPE_ICON,
  FLAG_CHECKERED_ICON,
  GLOBE_ICON,
  HOME_ICON,
  INFO_CIRCLE_ICON,
  MAP_MARKED_ICON,
  PASSPORT_ICON,
  PLANE_ICON,
  QUESTION_CIRCLE_ICON,
  SIGN_IN_ICON,
  SIGN_OUT_ICON,
  TAGS_ICON,
  TIMES_ICON,
  USER_CIRCLE_ICON,
  USER_PLUS_ICON,
  USER_SHIELD_ICON,
} from '@/utils/data/svgIcons';
import { prefetchRoute } from '@/utils/navigation/prefetchRoute';
import SvgIcon from '@/components/common/SvgIcon';
import SiteName from './SiteName';
// The bar's look, scoped to [data-site-bar]
import '@/styles/siteBar.css';

// The page you're on is in gold words alone on a wide screen (20 Dec 2026, the user's wish; a
// burgundy pill in the menu below 1200px): the link the address matches, or `current`
// whatever the address (the hero lab's copies of the bar draw Home as the page you're on).
// Sign Up is the bar's one call to action, a gold-edged pill (`sign-up`).
const linkClass =
  (path, current) =>
  ({ isActive }) =>
    [(isActive || path === current) && 'current', path === SIGN_UP_PAGE_URL && 'sign-up'].filter(Boolean).join(' ') || undefined;

// Each way on's icon in the menu (below 1200px), as the account page's index has one for each
// section. From svgIcons.js, never react-icons: the bar is on every page. The Admin pages' own
// links have none, as the smaller pills under it
const NAV_ICONS = {
  [HOME_PAGE_URL]: HOME_ICON,
  [MAP_PAGE_URL]: MAP_MARKED_ICON,
  [BUCKET_LIST_PAGE_URL]: CLIPBOARD_CHECK_ICON,
  [CHALLENGES_PAGE_URL]: FLAG_CHECKERED_ICON,
  [ABOUT_PAGE_URL]: INFO_CIRCLE_ICON,
  [COUNTRIES_SECTION.href]: GLOBE_ICON,
  [FAQ_PAGE_URL]: QUESTION_CIRCLE_ICON,
  [PASSPORT_PAGE_URL]: PASSPORT_ICON,
  // An open book for the scrapbook, not a photo (25 Dec 2026, the user's wish)
  [SCRAPBOOK_PAGE_URL]: BOOK_OPEN_ICON,
  [PRICING_PAGE_URL]: TAGS_ICON,
  [CONTACT_PAGE_URL]: ENVELOPE_ICON,
  [ACCOUNT_PAGE_URL]: USER_CIRCLE_ICON,
  [LOGIN_PAGE_URL]: SIGN_IN_ICON,
  [SIGN_UP_PAGE_URL]: USER_PLUS_ICON,
};

// A pill's parts in the menu: its icon in a ring before its words, an arrow after them (none on
// Logout, which goes nowhere: 20 Dec 2026, the user's wish); hidden in the row of links on a wide
// screen. The words stay the link's own text, so it's named by them; they're in a span of their
// own (nav-words), so the menu can centre their capitals as it does the icons (20 Dec 2026)
function NavIcon({ icon }) {
  if (!icon) return null;
  return (
    <span aria-hidden='true' className='nav-icon'>
      <SvgIcon icon={icon} />
    </span>
  );
}
const NavArrow = () => <SvgIcon icon={CHEVRON_RIGHT_ICON} className='nav-arrow' />;

// `end`: the link is the page you're on only at its own address, not the pages under it (the
// admin's Dashboard, /admin). `icon`: the menu's ring before its words (none for the Admin pages).
// `news`: a gold dot after its words, "new" for screen readers (a friends challenge with news
// since you last looked, docs/history/HISTORY.md job 23)
function SiteNavLink({ path, label, current, end = false, icon = null, news = false, onChoose }) {
  const prefetch = () => prefetchRoute(path);
  return (
    <NavLink to={path} end={end} className={linkClass(path, current)} onMouseEnter={prefetch} onFocus={prefetch} onTouchStart={prefetch} onClick={onChoose}>
      <NavIcon icon={icon} />
      <span className='nav-words'>
        {label}
        {news ? (
          <>
            <span aria-hidden='true' className='nav-dot' data-nav-news='' />
            <span className='sr-only'> (new)</span>
          </>
        ) : null}
      </span>
      <NavArrow />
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
 * Since 19 Dec 2026 (the user's wishes): the name a rectangular rubber stamp (SiteStamp), and the
 * menu below 1200px one of the site's cards, its ways on the account page's index's pills (cream,
 * each its icon in a ring and an arrow, the page you're on burgundy with a gold edge).
 * Since 20 Dec 2026 (the user's wishes): the menu button a gold burger or cross alone, no words or
 * pill; the chosen pill's icon with no ring, its arrow its edge's gold; no arrow on Logout.
 * Since 21 Dec 2026 (the user's pick from the design lab): the name a small round seal beside the
 * name and "Travel map" (SiteName), in place of the rubber stamp.
 */
export default function SiteHeader({ current = null }) {
  const { user, logout } = useAuth();
  const items = getNavLinkItemsArray(user);
  const [open, setOpen] = useState(false);
  // A friends challenge with news since you last looked: a dot on "Challenges" and the Menu button
  const challengeNews = useSyncExternalStore(subscribeChallengeNews, challengeNewsNow, challengeNewsAtBuild) && Boolean(user);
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
        <SiteName />
      </Link>
      {/* A dashed flight path with a plane across the room between the name's stub and the links,
          on a wide screen (21 Dec 2026, the user's wish: the bar more in the site's theme), two
          diamonds on it, evenly spaced, as the stops made on the way (the same day, the user's wish) */}
      <span aria-hidden='true' className='bar-route' data-bar-route=''>
        <span className='bar-route-stops'>
          <span data-bar-stop='' />
          <span data-bar-stop='' />
        </span>
        <SvgIcon icon={PLANE_ICON} />
      </span>
      {/* A burger while the menu is shut, a cross while it's open, no words (20 Dec 2026, the
          user's wish); named "Menu" for screen readers, aria-expanded saying which */}
      <button
        type='button'
        className='menu-toggle'
        aria-label='Menu'
        aria-expanded={open}
        aria-controls='site-nav'
        data-menu-icon={open ? 'cross' : 'burger'}
        onClick={() => setOpen((was) => !was)}
      >
        <SvgIcon icon={open ? TIMES_ICON : BARS_ICON} />
        {challengeNews && !open ? <span aria-hidden='true' className='menu-dot' data-menu-news='' /> : null}
      </button>
      <nav id='site-nav' aria-label='Main' data-open={open || undefined}>
        <ul>
          {items.map(({ path, label, subpages }) =>
            subpages ? (
              <li key={label}>
                <details>
                  <summary>
                    <NavIcon icon={USER_SHIELD_ICON} />
                    <span className='nav-words'>{label}</span>
                    <NavArrow />
                  </summary>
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
                <SiteNavLink path={path} label={label} current={current} icon={NAV_ICONS[path]} news={path === CHALLENGES_PAGE_URL && challengeNews} onChoose={close} />
              </li>
            ),
          )}
          {user ? (
            <li>
              <button type='button' onClick={handleLogout} aria-busy={loggingOut} aria-label={`Log out ${user.email} from ${CompanyName}`}>
                <NavIcon icon={SIGN_OUT_ICON} />
                <span className='nav-words'>{loggingOut ? 'Logging out…' : 'Logout'}</span>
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
