// The addresses a set of country pages makes: the index and one per country, or none at
// all (no index without a page to list). Pure and tiny: App.jsx's eager bundle and the
// build scripts both use it.
import { COUNTRIES_PAGE_URL, countryPagePath } from '../constants/routes.js';

// The section, named one way in the nav, the footer link and the breadcrumbs: "Travel"
// (3 Dec 2026, the user's wish). The index page's own h1 stays "Countries" (countryMeta.js)
export const COUNTRIES_SECTION = { name: 'Travel', href: COUNTRIES_PAGE_URL };

export const countryRoutesFor = (pages) =>
  pages.length ? [COUNTRIES_PAGE_URL, ...pages.map((page) => countryPagePath(page.slug))] : [];
