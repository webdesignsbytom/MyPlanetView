import React from 'react';
// Icons
import { FiHeart, FiUser, FiUsers } from 'react-icons/fi';
// Data
import { aboutGroups } from '@/utils/data/aboutData';
import { travellerPicture } from '@/utils/about/aboutPictures';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';
import GroupTrail from './GroupTrail';
// Styles
import '@/styles/stubTicket.css';

const GROUP_ICONS = {
  solo: FiUser,
  couple: FiHeart,
  family: FiUsers,
};

// Each stamp's tilt, as a rubber stamp pressed by hand
const TILTS = ['-rotate-12', 'rotate-6', '-rotate-6'];

// A card's photo is about a third of the page's width from md, the whole width before
const PHOTO_SIZES = '(min-width: 768px) 30vw, 100vw';

// A punched notch where the perforation meets the ticket's edge, showing the page's ground (as
// common/StubTicket's)
const NOTCH = 'absolute -top-2.5 size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * "Who it is for" (17 Dec 2026, the user's design): its heading on the paper, then a ticket for
 * each kind of map (20 Dec 2026, the user's wish: the cream photo cards "just dont work with the
 * sites theme", so the site's ticket, as "What you can keep" above them, styles/stubTicket.css).
 * Its photo across the top, out to the ticket's edge and cut off by its rounded corners, down to
 * the perforation, with no frame (licences needing no credit: utils/about/aboutPictures.js), torn off along
 * the dashed perforation punched at both ends; then its icon as a tilted gold rubber stamp with who it is for in gold capitals
 * beside it, its h3 over a gold swash and its words from the card's left (19 Dec 2026, the user's
 * wishes), and at its foot gold dashed trails to a drawing, different for each (GroupTrail; 20 Dec
 * 2026, the user's wish: no barcodes). Three in a row from md, each as tall as the tallest.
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
      {/* A third of the gap below lg, and a third less across from xl (24 Dec 2026, the user's wishes) */}
      <ul className='grid gap-2 md:grid-cols-3 lg:gap-6 xl:gap-x-4'>
        {aboutGroups.items.map(({ id, who, title, text }, index) => {
          const Icon = GROUP_ICONS[id];
          const picture = travellerPicture(id);
          return (
            <li key={id} data-about-group={id} className='stub-ticket relative grid grid-rows-[auto_auto_1fr] overflow-hidden'>
              {/* The photo runs out to the ticket's edge, past its dashed line, and the ticket's
                  own rounded corners cut it off (the li's overflow-hidden), so its top corners
                  are the card's curve exactly (20 Dec 2026, the user's wish: set 7px inside, its
                  own corners never matched the dashed line's) */}
              {picture ? (
                <picture data-about-group-photo='' className='block aspect-[3/2] bg-atlas-deep'>
                  <source type='image/avif' srcSet={picture.avif} sizes={PHOTO_SIZES} />
                  <img src={picture.src} srcSet={picture.webp} sizes={PHOTO_SIZES} alt='' loading='lazy' decoding='async' className='block size-full object-cover' />
                </picture>
              ) : null}
              <span aria-hidden='true' data-about-group-perforation='' className='relative border-t-2 border-dashed border-atlas-gold-muted'>
                <span className={`${NOTCH} -left-2.5`} />
                <span className={`${NOTCH} -right-2.5`} />
              </span>
              <div className='grid grid-rows-[auto_auto_auto_1fr_auto] gap-2 px-6 pb-6 pt-5' data-about-group-words=''>
                <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4' data-about-group-head=''>
                  <span
                    aria-hidden='true'
                    data-about-group-stamp=''
                    className={`grid size-14 place-items-center rounded-full border-4 border-double border-atlas-gold text-2xl text-atlas-gold ${TILTS[index % TILTS.length]}`}
                  >
                    {Icon ? <Icon /> : null}
                  </span>
                  <span className='text-2xs font-bold uppercase leading-tight tracking-xl text-atlas-gold' data-about-group-who=''>
                    {who}
                  </span>
                </span>
                <h3 className='pt-2 text-xl font-bold leading-snug'>{title}</h3>
                <GoldSwash className='h-3.5 w-24 text-atlas-gold' />
                <p className='leading-relaxed'>{text}</p>
                <GroupTrail kind={id} className='self-end justify-self-end' />
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

export default AboutGroups;
