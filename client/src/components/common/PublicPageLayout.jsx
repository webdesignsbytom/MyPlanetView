import React from 'react';
// Components
import SitePage from '@/components/site/SitePage';

/**
 * The public pages' page (About, FAQ, Pricing, Contact, legal, the country guides and month
 * pages, 404, maintenance, email checks) and the trip page's (a trip, or a share link's), in
 * the atlas look since 3 Dec 2026 (the user's wish: the home page's style for every page but
 * the map): the site's top bar, the page's one <main> as a column of cards on the cream paper
 * or the navy leather (light or dark mode), then the footer.
 * `mainProps` carries the page's own aria-labelledby / aria-describedby / aria-busy, and `width`
 * its column's widest. `layout` 'middle' puts one card in the middle of the room between the bar
 * and the footer instead (the 404).
 */
function PublicPageLayout({ children, mainProps = {}, footer = true, width, layout = 'column' }) {
  return (
    <SitePage layout={layout} footer={footer} mainProps={mainProps} {...(width ? { width } : {})}>
      {children}
    </SitePage>
  );
}

export default PublicPageLayout;
