import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { DEV_HERO_LAB_PAGE_URL, HOME_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { HERO_DESIGNS, NAVY_BAND } from '@/utils/heroLab/heroOptions';
// The leather's grain over the navy (styles/index.css atlas-leather's tile, which on light mode's
// paper the page turns cream, so it's laid on here)
import leatherTile from '@/assets/site/dark-leather.png';

const LEATHER = { backgroundImage: `url(${leatherTile})` };
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import SitePage from '@/components/site/SitePage';
import SiteHeader from '@/components/site/SiteHeader';
import LabHero from '@/components/heroLab/LabHeroes';
import BackToTop from '@/components/designLab/BackToTop';

/**
 * Dev server only (/dev/hero-lab; 22 Dec 2026, the user's wish: "hate the home page hero. make a
 * new dev page, and design some radically different heros for me"; redrawn the same day from the
 * site's own parts, only "Camera roll to map" kept): the home page's top drawn several ways
 * (utils/heroLab/heroOptions.js, components/heroLab/LabHeroes.jsx),
 * numbered to be picked by number, each as wide as the page with a button to it at the top. The
 * words are the same in each, the home page's message; the photos are the home page's own. Their
 * buttons go to sign up. No tests (the user's rule for the labs).
 */
function HeroLabPage() {
  const pageHelmet = helmetData[DEV_HERO_LAB_PAGE_URL];
  return (
    <SitePage layout='column' width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'hero-lab-heading' }}>
      <HelmetItem PageName={pageHelmet.pageName} desc={pageHelmet.desc} indexing={pageHelmet.indexing} canonicalPath={DEV_HERO_LAB_PAGE_URL} />
      <header className='grid gap-3'>
        <h1 id='hero-lab-heading' className='font-atlas text-3xl text-ground-title'>
          Hero lab
        </h1>
        <p className='max-w-2xl text-sm'>
          The home page’s top, drawn from the site’s own parts: About’s top, its deckle-edged prints, postmarks and stamps, the tickets and the home page’s pictures of the site. Pick one by its number. Each has the home page’s words and photos; narrow the window to see it on a phone.
        </p>
        <nav aria-label='Heroes' className='pt-2'>
          <ul className='grid grid-cols-[repeat(auto-fill,minmax(12rem,1fr))] gap-2'>
            {HERO_DESIGNS.map((design, i) => (
              <li key={design.id} className='grid'>
                <Link to={`${DEV_HERO_LAB_PAGE_URL}#hero-${design.id}`} className='btn-paper [--btn-size:1rem]'>
                  {i + 1}. {design.name}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </header>
      {/* Each design as the top of the page it would be: the site's bar over it (a copy, inert, so
          its links and menu button are never tabbed to or read twice), the hero on the page's
          ground under it, in a frame of their own; well apart, a gold rule between them */}
      <ol className='grid gap-y-16 pt-10 sm:gap-y-24'>
        {HERO_DESIGNS.map((design, i) => (
          <li key={design.id} id={`hero-${design.id}`} className={`grid scroll-mt-6 content-start gap-4 ${i ? 'border-t-2 border-ground-gold pt-16 sm:pt-24' : ''}`} data-hero-lab-design={design.id}>
            <h2 className='text-2xl font-semibold text-ground-title'>
              {i + 1}. {design.name}
            </h2>
            <p className='max-w-3xl text-sm text-ground-muted'>{design.about}</p>
            <div className='grid overflow-hidden rounded-xl border border-atlas-gold-muted shadow-paper'>
              <div inert aria-hidden='true'>
                <SiteHeader current={HOME_PAGE_URL} />
              </div>
              {/* A blue one on the site's navy leather, in light and dark mode alike; one that draws
                  its own grounds (`bleed`) edge to edge, with no room round it */}
              <div className={`grid ${design.bleed ? '' : 'px-4 pb-16 pt-10 sm:px-8 lg:pt-14'} ${design.navy ? NAVY_BAND : ''}`} style={design.navy ? LEATHER : undefined}>
                <LabHero design={design.hero || design.id} navy={design.navy} headingId={`hero-${design.id}-title`} />
              </div>
            </div>
          </li>
        ))}
      </ol>
      <BackToTop />
    </SitePage>
  );
}

export default HeroLabPage;
