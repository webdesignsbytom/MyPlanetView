// The country pages this build has, from the country-pages Vite plugin
// (scripts/country-pages.mjs): the checked ones in a build, drafts too on the dev server.
import { COUNTRY_PAGES, HAS_COUNTRY_PAGES, loadCountryIndex, loadCountryPage } from 'virtual:country-pages';
// Constants
import { TRAVEL_PAGE_URL } from '../constants/routes.js';
// Utils
import { countryGuideMoves, countryRoutesFor, guidePathOf } from './countryRoutes.js';

export { COUNTRY_PAGES, HAS_COUNTRY_PAGES, loadCountryIndex, loadCountryPage };

// '/travel', '/travel/<continent>' for each continent with guides and each guide's
// '/travel/<continent>/<slug>', or nothing at all
export const COUNTRY_ROUTES = countryRoutesFor(COUNTRY_PAGES);

// Each guide's old address, /countries/<slug>, sent on to its new one (App.jsx; the hosts' own
// redirects come from scripts/prerender.mjs)
export const COUNTRY_GUIDE_MOVES = countryGuideMoves(COUNTRY_PAGES);

const GUIDE_PATHS = new Map(COUNTRY_PAGES.map((page) => [page.slug, guidePathOf(page)]));

/** A guide's address from its slug alone (/travel/europe/france); /travel for a slug this build has no guide for. */
export const countryPagePath = (slug) => GUIDE_PATHS.get(slug) ?? TRAVEL_PAGE_URL;

// Links to the section (the footer's) wait for a page that's been checked, even in
// development, where drafts can be opened by their address
export const HAS_CHECKED_COUNTRY_PAGES = COUNTRY_PAGES.some((page) => page.status === 'checked');
