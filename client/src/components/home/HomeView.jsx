import React from 'react';
import { HOME_PAGE_URL } from '@/utils/constants/routes';
import SiteHeader from '@/components/site/SiteHeader';
import { SiteLookContext, useAtlasDocument } from '@/components/site/siteLook';
import FooterComponent from '@/components/footer/FooterComponent';
import HomeHero from './HomeHero';
import HomeSections from './HomeSections';
import AccountDeletedNote from './AccountDeletedNote';
// The home page's own look, scoped to [data-home-page]
import '@/styles/home.css';

/**
 * The home page: the site's bar, then one <main> with the top (HomeHero; 24 Dec 2026, the user's
 * pick from the hero lab: the words beside your world map and travel photos, stamped,
 * on the navy with a faint world map behind) and everything under it (HomeSections, since 21 Dec 2026, the user's wish: the home
 * page "made for perfect seo", showing off the site's features with lots of pictures, on the
 * site's own ground in light and dark mode), then the footer.
 */
export default function HomeView() {
  // The atlas look outside the page too: the cookie pop-up
  useAtlasDocument();

  return (
    <SiteLookContext.Provider value='atlas'>
      <div data-home-page=''>
        <SiteHeader current={HOME_PAGE_URL} />
        <main id='main-content' tabIndex={-1} aria-labelledby='home-heading'>
          {/* Only just after an account was deleted (AuthProvider deleteAccount) */}
          <AccountDeletedNote />
          <HomeHero />
          <HomeSections />
        </main>
        {/* On the site's own ground, as SitePage's, so it's the atlas's navy band in both modes */}
        <div className='atlas-page atlas-paperwork grid'>
          <FooterComponent />
        </div>
      </div>
    </SiteLookContext.Provider>
  );
}
