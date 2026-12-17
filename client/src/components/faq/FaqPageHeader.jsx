import React from 'react';
// Utils
import { faqHeroPictures } from '@/utils/faq/faqPictures';
// Components
import PrintsHero from '@/components/common/PrintsHero';
import FaqPostmark from './FaqPostmark';

/**
 * The FAQ page's top (17 Dec 2026, the user's design, "using the hero style and background colour
 * from the bucket list page"): "Frequently asked questions" between gold lines, the page's one h1,
 * "FAQ", large, and its two lines, level with the prints' top (the user's wish: not centred);
 * beside it three prints of the site itself (the user's wish:
 * "3 images ... photos of the website"; the world map, the passport, a country's own map: utils/
 * faq/faqPictures.js), a red "Travel guide" postmark on the front one (components/common/PrintsHero.jsx, the
 * bucket list's look, on the page's cream paper).
 */
function FaqPageHeader() {
  return (
    <PrintsHero
      name='faq'
      headingId='faq-title'
      kicker='Frequently asked questions'
      title='FAQ'
      lines={['Find the answers you need', 'for your next adventure.']}
      linesId='faq-subtitle'
      pictures={faqHeroPictures()}
      photoAspect='2/1'
      wordsAt='top'
      postmark={<FaqPostmark />}
    />
  );
}

export default FaqPageHeader;
