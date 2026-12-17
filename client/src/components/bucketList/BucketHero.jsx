import React from 'react';
// Assets
import postmarkPicture from '@/assets/bucketList/travel-postmark-640.png';
// Utils
import { heroPictures } from '@/utils/bucketList/bucketHero';
// Components
import PrintsHero, { POSTMARK_PLACE } from '@/components/common/PrintsHero';
// Styles: the page's own
import '@/styles/bucketList.css';

/**
 * The bucket list page's top (16 Dec 2026, the user's design): "One day, someday" between gold
 * lines, the page's one h1 large, a short gold rule and two lines under it; beside it from `lg`
 * (under it before), two photos on deckle-edged prints, tilted, under an airmail postmark (the
 * photos utils/bucketList/bucketHero.js `HERO_PHOTO_SLUGS`, which need no credit, built into the
 * site with the page). The look is components/common/PrintsHero.jsx, which the FAQ's top shares
 * (17 Dec 2026). Its words are the ground's: navy with the darker gold on light mode's paper, as in
 * the user's picture, cream with gold on dark mode's leather (its navy copy, 16 Dec 2026).
 */
function BucketHero({ headingId }) {
  return (
    <PrintsHero
      name='bucket'
      headingId={headingId}
      kicker='One day, someday'
      title='Bucket list'
      lines={['Life is full of extraordinary experiences.', 'Make a list of the ones you want to make your own.']}
      pictures={heroPictures()}
      postmark={<HeroPostmark />}
    />
  );
}

// The user's own "Travel bucket list" postmark (16 Dec 2026: it replaced one drawn in code): its
// ring and plane, and wavy lines running off to its right, in yellow ink on a transparent ground,
// built into the site with the page (assets/bucketList/travel-postmark-640.png: one ink, so a
// 16-colour PNG, 31 KB, is smaller than a WebP or AVIF of it). Nothing behind it: the print
// shows through the ink, as on a real postmark (the user's wish). Decorative.
function HeroPostmark() {
  return <img src={postmarkPicture} alt='' width={640} height={426} decoding='async' className={`${POSTMARK_PLACE} block h-auto`} data-bucket-postmark='' />;
}

export default BucketHero;
