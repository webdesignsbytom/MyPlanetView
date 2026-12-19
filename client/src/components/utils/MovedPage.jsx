import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { movedAppPath } from '@/utils/constants/routes';

/**
 * A page's old address (MOVED_PAGES and MOVED_APP_PAGES in utils/constants/routes.js): on to the
 * new one, keeping the query (a link's utm_ tags) and the hash, in place of the old entry in the
 * history. Given `to`, that page; without it, the same page under a moved browser-only page's new
 * address ('/vs/join/X' -> '/travel-showdown/join/X'). The hosts answer the old address with a 301
 * first (utils/seo/movedPages.js); this is the app's own way there, as on the dev server or a link
 * followed inside the site.
 */
function MovedPage({ to }) {
  const { pathname, search, hash } = useLocation();
  return <Navigate to={{ pathname: to ?? movedAppPath(pathname), search, hash }} replace />;
}

export default MovedPage;
