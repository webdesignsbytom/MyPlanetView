import React from 'react';
// Components
import SitePage from '@/components/site/SitePage';

/**
 * A signed-in page that isn't the map (the onboarding after sign-up, an emailed invite, the
 * account and admin pages, challenges, Vs mode, gifts, the passport, a shared slideshow or
 * postcard…), in the atlas look since 3 Dec 2026 (the user's wish: every page but the map in
 * the home page's style), as the public pages: the site's top bar, the page's one <main> as a
 * column of its paperwork (a TravelTicket, or a PageTitleCard and PaperCards) at most `width`
 * wide on the textured navy, then the footer.
 * `mainProps` carries the page's aria-labelledby / -describedby / aria-busy; `ground` the page's
 * ground, 'leather' or 'paper' (SitePage).
 */
function AppPageShell({ children, width = 'max-w-5xl', mainProps = {}, ground = 'leather' }) {
  return (
    <SitePage layout='column' width={width} footer mainProps={mainProps} ground={ground}>
      {children}
    </SitePage>
  );
}

export default AppPageShell;
