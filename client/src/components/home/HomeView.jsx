import React, { useRef, useState } from 'react';
import useHomeGlobe from '@/hooks/useHomeGlobe';
import { HOME_PAGE_URL } from '@/utils/constants/routes';
import SiteHeader from '@/components/site/SiteHeader';
import { SiteLookContext, useAtlasDocument } from '@/components/site/siteLook';
import FooterComponent from '@/components/footer/FooterComponent';
import HomeHeroPicture from './HomeHeroPicture';
import HomeIntro from './HomeIntro';
import HomeGlobe from './HomeGlobe';
import HomePlaceDialog from './HomePlaceDialog';
import HomeSections from './HomeSections';
// The home page's own look, scoped to [data-home-page]
import '@/styles/home.css';

// A modal dialog where the browser has them; jsdom (the unit tests) just shows it open
function showDialog(node) {
  if (!node || node.open) return;
  if (typeof node.showModal === 'function') node.showModal();
  else node.setAttribute('open', '');
}
function shutDialog(node) {
  if (!node?.hasAttribute('open')) return;
  if (typeof node.close === 'function') node.close();
  else node.removeAttribute('open');
}

/**
 * The home page (29 Nov 2026, the user's wish: the draft at /dev/home, with its background
 * picture 19, made the real one), from the user's design (a Next.js mock-up, deleted 7 Dec 2026): its own bar
 * with the site's real links, then the hero, the user's travel collage behind the title and
 * features on the left, the Earth turning on the right with three destination cards, each
 * opening its photo (with its credit); the button signs up (or opens your map). Under the hero,
 * `children` (the dev page's picker of other pictures to try).
 * `picture` ({ id, src }) swaps the hero's picture for another (the dev page's choice).
 * Since 21 Dec 2026 (the user's wish: the home page "made for perfect seo", showing off the site's
 * features with lots of pictures), the hero is the top of one <main> with everything under it
 * (HomeSections, on the site's own ground in light and dark mode), and the footer is back.
 */
export default function HomeView({ picture = null, children = null }) {
  // The atlas look outside the page too: the cookie pop-up
  useAtlasDocument();
  const dialogRef = useRef(null);
  const globe = useHomeGlobe({ dialogRef });
  const [place, setPlace] = useState(null);

  const openPlace = (chosen) => {
    setPlace(chosen);
    showDialog(dialogRef.current);
  };

  return (
    <SiteLookContext.Provider value='atlas'>
      <div data-home-page=''>
        {/* Home is the page you're on here, the dev page's copy (/dev/home) too */}
        <SiteHeader current={HOME_PAGE_URL} />
        <main id='main-content' tabIndex={-1} aria-labelledby='home-heading'>
          <div className='hero'>
            <HomeHeroPicture picture={picture} />
            <HomeIntro />
            <HomeGlobe globe={globe} onOpenPlace={openPlace} />
          </div>
          {children}
          <HomeSections />
        </main>
        <HomePlaceDialog dialogRef={dialogRef} place={place} onClose={() => shutDialog(dialogRef.current)} />
        {/* On the site's own ground, as SitePage's, so it's the atlas's navy band in both modes */}
        <div className='atlas-page atlas-paperwork grid'>
          <FooterComponent />
        </div>
      </div>
    </SiteLookContext.Provider>
  );
}
