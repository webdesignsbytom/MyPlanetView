import React from 'react';
// Utils
import { ABOUT_PAGE_URL, CONTACT_PAGE_URL, FAQ_PAGE_URL, HOME_PAGE_URL, LOGIN_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { COUNTRIES_SECTION } from '@/utils/countries/countryRoutes';
import { CHEVRON_RIGHT_ICON } from '@/utils/data/svgIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';
import SiteStamp from '@/components/site/SiteStamp';
// Styles
import '@/styles/signUpLab.css';

// A signed-out visitor's links, as the bar has them, Home the page you're on
const LINKS = [
  [HOME_PAGE_URL, 'Home'],
  [ABOUT_PAGE_URL, 'About'],
  [COUNTRIES_SECTION.href, COUNTRIES_SECTION.name],
  [FAQ_PAGE_URL, 'FAQ'],
  [PRICING_PAGE_URL, 'Pricing'],
  [CONTACT_PAGE_URL, 'Contact'],
  [LOGIN_PAGE_URL, 'Login'],
];

/**
 * A copy of the site bar (components/site/SiteHeader.jsx) as a visitor sees it on a wide screen,
 * its Sign Up in one of the looks. The bar's own stylesheet draws it; the looks are
 * styles/signUpLab.css. Below 1200px the bar hides its links behind the menu, so these show only
 * from 1200px wide. The links go to their pages.
 */
export default function SignUpSample({ look }) {
  return (
    <div data-site-bar='' className='rounded-lg'>
      <span className='wordmark'>
        <SiteStamp />
      </span>
      <nav aria-label={`Sign Up sample: ${look.name}`}>
        <ul>
          {LINKS.map(([to, label]) => (
            <li key={to}>
              <a href={to} className={to === HOME_PAGE_URL ? 'current' : undefined}>
                {label}
              </a>
            </li>
          ))}
          <li>
            <a href={SIGN_UP_PAGE_URL} className='sign-up' data-sign-up-look={look.id}>
              Sign Up
              <SvgIcon icon={CHEVRON_RIGHT_ICON} className='nav-arrow' />
            </a>
          </li>
        </ul>
      </nav>
    </div>
  );
}
