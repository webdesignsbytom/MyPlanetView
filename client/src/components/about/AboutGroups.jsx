import React from 'react';
// Icons
import { FiHeart, FiUser, FiUsers } from 'react-icons/fi';
// Data
import { aboutGroups } from '@/utils/data/aboutData';
import { travellerPicture } from '@/utils/about/aboutPictures';
// Components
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
 * domain or CC0: utils/about/aboutPictures.js), its icon on a gold-brown disc over the photo's
 * lower edge, its h3 beside the disc and its words under; three in a row from md.
 */
function AboutGroups() {
  return (
    <section aria-labelledby='about-groups-title' className='grid gap-8' data-about-groups=''>
      <header className='about-paper grid justify-items-center gap-3 text-center'>
        <LinedKicker size='small'>{aboutGroups.kicker}</LinedKicker>
        <h2 id='about-groups-title' className='max-w-3xl text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
          {aboutGroups.title}
        </h2>
      </header>
      <ul className='grid gap-6 md:grid-cols-3'>
        {aboutGroups.items.map(({ id, title, text }) => {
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
              {/* Beside the disc: its title, then its words */}
              <div className='grid gap-2 pb-6 pl-[5.75rem] pr-5 pt-2'>
                <h3 className='text-xl font-bold leading-snug'>{title}</h3>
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
