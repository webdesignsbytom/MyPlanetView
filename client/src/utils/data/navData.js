// Constants
import {
  HOME_PAGE_URL,
  ABOUT_PAGE_URL,
  CONTACT_PAGE_URL,
  FAQ_PAGE_URL,
  PRICING_PAGE_URL,
  SIGN_UP_PAGE_URL,
  LOGIN_PAGE_URL,
  ACCOUNT_PAGE_URL,
  ADMIN_PAGE_URL,
  ADMIN_CONTACT_FORM_PAGE_URL,
  ADMIN_USERS_PAGE_URL,
  ADMIN_EVENTS_PAGE_URL,
  ADMIN_PROMO_CODES_PAGE_URL,
  ADMIN_OFFERS_PAGE_URL,
  ADMIN_OFFER_RESULTS_PAGE_URL,
  ADMIN_FEEDBACK_PAGE_URL,
  MAP_PAGE_URL,
  PASSPORT_PAGE_URL,
  CHALLENGES_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
} from '../constants/routes';
// Utils
import { hasRole, ROLES } from '../user/permissions';
import { HAS_CHECKED_COUNTRY_PAGES } from '../countries/countryPages';
import { COUNTRIES_SECTION } from '../countries/countryRoutes';

// Only routed pages; auth links depend on the user
export const getNavLinkItemsArray = (user) => [
  // Home first, for everyone
  { path: HOME_PAGE_URL, label: 'Home' },

  // Signed in: your map next (then About: 20 Dec 2026, the user's wish, "make about come after my
  // map"), then its bucket list (10 Dec 2026, the user's wish: a way to the list's page from
  // outside the map) and the challenges
  ...(user ? [{ path: MAP_PAGE_URL, label: 'My Map' }] : []),
  { path: ABOUT_PAGE_URL, label: 'About' },
  ...(user
    ? [
        { path: BUCKET_LIST_PAGE_URL, label: 'Bucket List' },
        { path: CHALLENGES_PAGE_URL, label: 'Challenges' },
      ]
    : []),

  // Core pages (the legal pages are linked from the footer). The country guides ("Travel")
  // once one is published (before that, /countries doesn't exist), as in the footer
  ...(HAS_CHECKED_COUNTRY_PAGES ? [{ path: COUNTRIES_SECTION.href, label: COUNTRIES_SECTION.name }] : []),
  { path: FAQ_PAGE_URL, label: 'FAQ' },
  // Signed in, your passport in Pricing's place (3 Dec 2026, the user's wish), then your scrapbook
  // (24 Dec 2026, the user's wish)
  ...(user
    ? [
        { path: PASSPORT_PAGE_URL, label: 'Passport' },
        { path: SCRAPBOOK_PAGE_URL, label: 'Scrapbook' },
      ]
    : [{ path: PRICING_PAGE_URL, label: 'Pricing' }]),
  { path: CONTACT_PAGE_URL, label: 'Contact' },

  // Admin
  ...(hasRole(user, ROLES.ADMIN, ROLES.DEVELOPER)
    ? [
        {
          label: 'Admin',
          subpages: [
            // `end`: the page you're on only at /admin itself, as every admin page's address starts
            // with it (17 Dec 2026, the user's report: Dashboard and Travel Offers both lit up)
            { path: ADMIN_PAGE_URL, label: 'Dashboard', end: true },
            { path: ADMIN_CONTACT_FORM_PAGE_URL, label: 'Contact Forms' },
            { path: ADMIN_USERS_PAGE_URL, label: 'Users' },
            { path: ADMIN_PROMO_CODES_PAGE_URL, label: 'Promo Codes' },
            { path: ADMIN_OFFERS_PAGE_URL, label: 'Travel Offers' },
            { path: ADMIN_OFFER_RESULTS_PAGE_URL, label: 'Ad Analytics' },
            { path: ADMIN_FEEDBACK_PAGE_URL, label: 'Feedback' },
            ...(hasRole(user, ROLES.DEVELOPER)
              ? [{ path: ADMIN_EVENTS_PAGE_URL, label: 'Audit Log' }]
              : []),
          ],
        },
      ]
    : []),

  // Account
  ...(user
    ? [{ path: ACCOUNT_PAGE_URL, label: 'Account' }]
    : [
        { path: LOGIN_PAGE_URL, label: 'Login' },
        { path: SIGN_UP_PAGE_URL, label: 'Sign Up' },
      ]),
];
