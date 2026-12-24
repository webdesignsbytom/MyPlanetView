import React, { useCallback, useEffect, useRef, useState } from 'react';
// Utils
import { sheetSpot, scrapbookSheet } from '@/utils/scrapbook/sights';

// The tiles are drawn at this share of their size on the sheets (120 × 96 there, 90 × 72 here)
const SCALE = 0.75;
// A sheet is fetched once one of its tiles is this close to the screen
const AHEAD = '400px 0px';

const allSheets = (landmarks) => new Set(landmarks.map((landmark) => sheetSpot(landmark.wikidataId)?.sheet).filter((sheet) => sheet !== undefined));

/**
 * The landmarks still to see, under the sights seen (15 Dec 2026, the user's wish: "the greyed
 * out ones in a grid like this", a collector's poster of every character, small and named): a
 * grey tile each, its little model cut from one of a few shared sheets (utils/scrapbook/
 * scrapbookSheets.js, made by images/src/tools/scrapbook-sheets.mjs), so the grid fetches a handful of
 * files, never one per landmark. A sheet is fetched only once one of its tiles nears the screen
 * (one IntersectionObserver for every tile), so someone who never scrolls down fetches none. A
 * landmark with no model yet is an empty slot. Not interactive: each tile is its name, the
 * picture decorative.
 */
function ScrapbookGrid({ landmarks }) {
  // The sheets wanted so far (by index); every one at once where the browser can't tell
  const [wanted, setWanted] = useState(() => (typeof IntersectionObserver === 'undefined' ? allSheets(landmarks) : new Set()));
  const observerRef = useRef(null);
  const tilesRef = useRef(new Set());

  useEffect(() => {
    if (typeof IntersectionObserver === 'undefined') return undefined;
    const observer = new IntersectionObserver(
      (entries) => {
        const sheets = entries.filter((entry) => entry.isIntersecting).map((entry) => Number(entry.target.dataset.sheet));
        if (!sheets.length) return;
        setWanted((current) => {
          if (sheets.every((sheet) => current.has(sheet))) return current;
          const next = new Set(current);
          for (const sheet of sheets) next.add(sheet);
          return next;
        });
      },
      { rootMargin: AHEAD },
    );
    observerRef.current = observer;
    for (const tile of tilesRef.current) observer.observe(tile);
    return () => {
      observer.disconnect();
      observerRef.current = null;
    };
  }, []);

  // Each tile with a model is watched while it's on the page
  const watch = useCallback((node) => {
    if (!node) return undefined;
    tilesRef.current.add(node);
    observerRef.current?.observe(node);
    return () => {
      tilesRef.current.delete(node);
      observerRef.current?.unobserve(node);
    };
  }, []);

  return (
    <ul className='grid grid-cols-[repeat(auto-fill,minmax(6rem,1fr))] gap-x-2 gap-y-4' data-sight-grid=''>
      {landmarks.map((landmark) => {
        const spot = sheetSpot(landmark.wikidataId);
        const sheet = spot ? scrapbookSheet(spot.sheet) : null;
        const ready = Boolean(sheet) && wanted.has(spot.sheet);
        return (
          <li
            key={landmark.id}
            ref={sheet ? watch : undefined}
            className='grid justify-items-center content-start gap-1 text-center'
            data-sight-tile={landmark.id}
            data-sheet={sheet ? spot.sheet : undefined}
            data-ready={ready ? 'true' : undefined}
          >
            <span
              aria-hidden='true'
              className='scrap-tile-picture'
              data-ready={ready ? '' : undefined}
              style={
                sheet
                  ? {
                      '--sheet-avif': `url("${sheet.avif}")`,
                      '--sheet-webp': `url("${sheet.webp}")`,
                      '--sheet-size': `${sheet.width * SCALE}px ${sheet.height * SCALE}px`,
                      '--sheet-at': `${-spot.x * SCALE}px ${-spot.y * SCALE}px`,
                    }
                  : undefined
              }
            >
              {sheet ? null : <span className='scrap-tile-empty'>?</span>}
            </span>
            <span className='line-clamp-2 text-2xs leading-snug opacity-80 [overflow-wrap:anywhere]'>{landmark.name}</span>
          </li>
        );
      })}
    </ul>
  );
}

export default ScrapbookGrid;
