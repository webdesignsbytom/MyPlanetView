import { useEffect, useMemo, useState } from 'react';
// Utils
import { bestCountryOutline, countryOutline, preloadOutlineDetail } from '@/utils/map/countryOutline';
import { keptDetailedOutline } from '@/utils/map/detailedOutlines';

const optionsFor = (pad) => (pad === undefined ? {} : { pad });

/**
 * A place's outline on its own (countryOutline.js), for drawing: a small place's from its
 * detailed outline (17 Dec 2026, the user's report: Bali was a jagged polygon), at once when
 * it's been fetched this visit (the celebration waits for it; the world map, zoomed in, has
 * fetched the places it showed), else the usual one until it's here. `fetch` false holds the
 * fetch back (a scrapbook page off the screen), drawing the detailed outline only if it's here
 * already. Null for a place with no shape.
 */
export default function useCountryOutline(code, { pad, fetch = true } = {}) {
  const usual = useMemo(() => countryOutline(code, optionsFor(pad)), [code, pad]);
  // The place whose detailed outline arrived while drawn
  const [arrived, setArrived] = useState(null);
  const detailHere = Boolean(usual?.wantsDetail && (arrived === code || keptDetailedOutline(code)));
  const outline = useMemo(() => (detailHere ? bestCountryOutline(code, optionsFor(pad)) : usual), [detailHere, code, pad, usual]);

  useEffect(() => {
    if (!fetch || !usual?.wantsDetail || keptDetailedOutline(code)) return undefined;
    let live = true;
    preloadOutlineDetail(code).then(() => {
      if (live && keptDetailedOutline(code)) setArrived(code);
    });
    return () => {
      live = false;
    };
  }, [code, usual, fetch]);

  return outline;
}
