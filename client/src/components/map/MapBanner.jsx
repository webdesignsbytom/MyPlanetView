import React from 'react';
// Components
import SupporterBadge from '@/components/plans/SupporterBadge';
import { useAtlasLook } from '@/components/site/siteLook';

// The ribbon's parts behind the band, as a vintage banner draws them. The tails hang a
// little lower than the band (top-3, -bottom-3) and reach under it; the folds are the
// ribbon's back showing where it turns under the band's lower corners. Shades of the
// banner's colour (--banner: the poster's deep red, or the map style's own), darker the
// further back.
const TAIL = 'absolute -bottom-3 top-3 w-15 bg-[var(--banner-tail)]';
const LEFT_TAIL = `${TAIL} -left-12 [clip-path:polygon(0_0,100%_0,100%_100%,0_100%,30%_50%)]`;
const RIGHT_TAIL = `${TAIL} -right-12 [clip-path:polygon(0_0,100%_0,70%_50%,100%_100%,0_100%)]`;
const FOLD = 'absolute top-full h-3 w-3 bg-[var(--banner-fold)]';

/**
 * my_planet's user banner (OwnerDisplayContainer), top centre on wide screens, where it
 * takes the title tag's place (MapExperience): a ribbon banner, a deep-red band stitched
 * along its edges, with swallowtail tails folded behind it and a shadow that follows its
 * shape. The map's name alone, in cream travel lettering between two stars (the user's
 * wish, 16 Nov 2026: the travellers' names over the map's name said the same thing twice,
 * and a second line wasn't needed at all). Hidden with its switch in the map settings, and
 * the title tag shows instead. A paying member's supporter badge (`supporter`, 24 Nov 2026,
 * the user's wish) is part of the banner, for everyone who opens the map, share links too:
 * a leather plate stitched into the band under the name (27 Nov 2026, the user's wish: it
 * hung below the band, apart from it).
 */
// In the atlas look (the map page's since 4 Dec 2026) the band is the atlas button's burgundy
// with gold lettering and stitching (atlas-paperwork's --banner tokens), the name in the book
// serif's bold capitals. Its words can't be selected (select-none; 4 Dec 2026, the user's wish:
// a drag or a double-click on the map highlighted them).
function MapBanner({ map, supporter = null }) {
  const atlas = useAtlasLook();
  return (
    <section aria-label='Map banner' className='pointer-events-auto grid select-none px-12 pb-3 [filter:drop-shadow(0_4px_5px_var(--cover-shade))]'>
      <div className='relative grid'>
        <span aria-hidden='true' className={LEFT_TAIL} />
        <span aria-hidden='true' className={RIGHT_TAIL} />
        <span aria-hidden='true' className={`${FOLD} left-0 [clip-path:polygon(0_0,100%_0,100%_100%)]`} />
        <span aria-hidden='true' className={`${FOLD} right-0 [clip-path:polygon(0_0,100%_0,0_100%)]`} />
        <div className='relative grid bg-[var(--banner)] p-1 text-[var(--banner-ink)]'>
          <div
            data-banner-band=''
            className='grid gap-1 border-y border-dashed border-[color-mix(in_oklab,var(--banner-ink)_50%,transparent)] px-5 py-1'
          >
            <div className='grid grid-cols-a1a items-center gap-3'>
              <span aria-hidden='true' className='text-xs'>
                ★
              </span>
              <p className={`text-center text-2xl uppercase leading-tight ${atlas ? 'font-bold tracking-wider' : 'font-travel tracking-wide'}`}>{map.name}</p>
              <span aria-hidden='true' className='text-xs'>
                ★
              </span>
            </div>
            {supporter ? (
              <div className='grid justify-items-center pb-0.5'>
                <SupporterBadge supporter={supporter} />
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </section>
  );
}

export default MapBanner;
