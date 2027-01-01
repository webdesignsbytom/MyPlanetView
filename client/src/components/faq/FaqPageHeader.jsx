import React from 'react';
// Utils
import { CompanyName } from '@/utils/constants/constants';
import { faqHeroPictures } from '@/utils/faq/faqPictures';
// Components
import PrintsHero from '@/components/common/PrintsHero';
import FaqPostmarks from './FaqPostmarks';

/**
 * The FAQ page's top (17 Dec 2026, the user's design, "using the hero style and background colour
 * from the bucket list page"): "Frequently asked questions" between gold lines, the page's one h1,
 * "My Planet View FAQ" (the site's name in it for search, as its own sized title, balanced over
 * two lines; 19 Dec 2026, the user's wish: it was "FAQ" alone, larger), and its three lines (what the questions cover, for readers and search; 19 Dec
 * 2026, the user's wish), a third of the way down beside the prints from lg (19 Dec
 * 2026, the user's wish: "the text on the faq page hero needs to come down a 1/3"; level with
 * their top before, never centred); beside it four prints of the site itself (the user's wish:
 * "3 images ... photos of the website", then "4 photos"; the world map, the passport, a country's
 * own map and the whole world: utils/faq/faqPictures.js), five stamps on them, each its own ink, "Travel guide" on the front one (FaqPostmarks; components/common/PrintsHero.jsx, the
 * bucket list's look, on the page's cream paper). On phones the words are centred (20 Dec 2026,
 * the user's wish).
 */
function FaqPageHeader() {
  return (
    <PrintsHero
      name='faq'
      headingId='faq-title'
      kicker='Frequently asked questions'
      title={`${CompanyName} FAQ`}
      titleSize='own'
      lines={['Answers about your private', 'travel map: privacy, photos,', 'plans and your account.']}
      linesId='faq-subtitle'
      pictures={faqHeroPictures()}
      photoAspect='2/1'
      wordsAt='third'
      centredOnPhones
      postmark={<FaqPostmarks />}
    />
  );
}

export default FaqPageHeader;
