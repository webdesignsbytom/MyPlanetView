import React from 'react';
// Icons
import { FiHeart, FiUser, FiUsers } from 'react-icons/fi';
// Data
import { aboutGroups } from '@/utils/data/aboutData';
import { travellerPicture } from '@/utils/about/aboutPictures';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';

const GROUP_ICONS = {
  solo: FiUser,
  couple: FiHeart,
  family: FiUsers,
};

// A card's photo is about a third of the page's width from md, the whole width before
const PHOTO_SIZES = '(min-width: 768px) 30vw, 100vw';

/**
 * "Who it is for" (17 Dec 2026, the user's design): its heading on the paper, then a card of
 * lighter paper for each kind of map, its photo across the top (people seen from behind, public
 * domain or CC0: utils/about/aboutPictures.js), its icon on a navy disc over the photo's lower
 * edge, then its h3 and words under the disc, from the card's left (19 Dec 2026, the user's
 * wishes: a blue disc, and no empty strip down the left beside the words); three in a row from md.
 */
function AboutGroups() {
  return (
    <section aria-labelledby='about-groups-title' className='grid gap-8' data-about-groups=''>
      <header className='about-paper ground-inset grid justify-items-center gap-3 text-center'>
        <LinedKicker size='small'>{aboutGroups.kicker}</LinedKicker>
        <h2 id='about-groups-title' className='max-w-3xl text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
          {aboutGroups.title}
        </h2>
      </header>
      <ul className='grid gap-6 md:grid-cols-3'>
        {aboutGroups.items.map(({ id, who, title, text }) => {
          const Icon = GROUP_ICONS[id];
          const picture = travellerPicture(id);
          return (
            <li key={id} data-about-group={id} className='about-photo-card grid content-start overflow-hidden'>
              {/* The photo and the disc share the first row, the disc over the photo's lower edge */}
              {picture ? (
                <picture className='col-start-1 row-start-1 block aspect-[3/2] overflow-hidden bg-atlas-deep'>
                  <source type='image/avif' srcSet={picture.avif} sizes={PHOTO_SIZES} />
                  <img src={picture.src} srcSet={picture.webp} sizes={PHOTO_SIZES} alt='' loading='lazy' decoding='async' className='block size-full object-cover' />
                </picture>
              ) : null}
              <span
                aria-hidden='true'
                className='about-badge relative col-start-1 row-start-1 grid size-14 translate-x-5 translate-y-1/2 place-items-center self-end justify-self-start rounded-full text-2xl'
              >
                {Icon ? <Icon /> : null}
              </span>
              {/* Who it's for in spaced gold capitals beside the disc (in the 1.75rem it hangs
                  below the photo, clear of it), then under the disc, lined up with its left edge,
                  its title over a small gold swash, then its words (19 Dec 2026, the user's wish:
                  "a little more style on the text sections") */}
              <div className='grid gap-2 px-5 pb-6 pt-2' data-about-group-words=''>
                <span className='about-group-who grid min-h-9 items-center pl-16 text-2xs font-semibold uppercase leading-tight tracking-xl' data-about-group-who=''>
                  {who}
                </span>
                <h3 className='pt-1 text-xl font-bold leading-snug'>{title}</h3>
                <GoldSwash className='about-group-swash h-3.5 w-24' />
                <p className='leading-relaxed'>{text}</p>
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

export default AboutGroups;
