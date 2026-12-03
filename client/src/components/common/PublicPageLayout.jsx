import React from 'react';
// Components
import SitePage from '@/components/site/SitePage';

/**
 * The public pages' page (About, FAQ, Pricing, Contact, legal, the country guides and month
 * pages, 404, maintenance, email checks), in the atlas look since 3 Dec 2026 (the user's wish:
 * the home page's style for every public page): the site's top bar, the page's one <main> as
 * a column of cards on the textured navy, then the footer. The trip page and a share link's
 * states keep the poster look's frame (PosterPageLayout).
 * `mainProps` carries the page's own aria-labelledby / aria-describedby / aria-busy.
 */
function PublicPageLayout({ children, mainProps = {}, footer = true }) {
  return (
    <SitePage layout='column' footer={footer} mainProps={mainProps}>
      {children}
    </SitePage>
  );
}

export default PublicPageLayout;
