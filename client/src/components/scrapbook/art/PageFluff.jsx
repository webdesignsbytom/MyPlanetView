import React, { memo, useEffect, useRef, useState } from 'react';
// Components
import Doodle from './Doodle';
// Utils
import { fluffFillers, pageFluff } from '@/utils/scrapbook/scrapbook';
import { freePlaces } from '@/utils/scrapbook/fluffPlaces';

// A box's place on the page, from their places on the screen and the page's scale there (the book
// picker shows its pages small)
const onPage = (rect, page, scale) => ({ x: (rect.left - page.left) / scale, y: (rect.top - page.top) / scale, width: rect.width / scale, height: rect.height / scale });

// Whether an element shows anything of its own: a picture, a drawing, words, or paper, a colour or
// a shadow behind it (not a box that only holds others, nor the faint words printed on a postcard
// page's paper)
function showsSomething(element) {
  const style = getComputedStyle(element);
  if (style.visibility === 'hidden' || Number(style.opacity) < 0.3) return false;
  const tag = element.tagName.toLowerCase();
  if (tag === 'img' || tag === 'svg' || tag === 'canvas' || tag === 'video') return true;
  for (const node of element.childNodes) if (node.nodeType === 3 && node.textContent.trim()) return true;
  return style.backgroundImage !== 'none' || !seeThrough(style.backgroundColor) || style.boxShadow !== 'none' || style.filter !== 'none';
}

// Whether a colour as the browser gives it is clear (its fourth part, its alpha, nothing)
function seeThrough(colour) {
  const parts = colour.split(',');
  return colour === 'transparent' || (parts.length === 4 && parseFloat(parts[3]) === 0);
}

// Everything on the page but its fluff (and the fluff round its edges), on the page
function whatsOnThePage(page, fluff, box, scale) {
  const taken = [];
  for (const element of page.querySelectorAll('*')) {
    if (fluff.contains(element) || (element.ownerSVGElement && element.tagName.toLowerCase() !== 'svg')) continue;
    const rect = element.getBoundingClientRect();
    if (rect.width && rect.height && showsSomething(element)) taken.push(onPage(rect, box, scale));
  }
  for (const bit of fluff.querySelectorAll('[data-spot]')) {
    const rect = bit.getBoundingClientRect();
    if (rect.width && rect.height) taken.push(onPage(rect, box, scale));
  }
  return taken;
}

/**
 * The empty places inside a page with what's drawn or stuck in each (scrapbook.js fluffFillers),
 * found once the page is laid out and again when it changes size or a picture on it arrives.
 * None while the page is turning (it's measured once it's flat again).
 */
function useFillers(fluffRef, id, paper, skipKey) {
  const [fillers, setFillers] = useState([]);
  useEffect(() => {
    const fluff = fluffRef.current;
    const page = fluff?.parentElement;
    if (!page || typeof ResizeObserver === 'undefined') return undefined;
    let timer = 0;
    let tries = 0;
    let last = '';
    const measure = () => {
      timer = 0;
      const box = page.getBoundingClientRect();
      if (!page.offsetWidth || !box.width) return;
      const scale = box.width / page.offsetWidth;
      if (Math.abs(box.height / page.offsetHeight - scale) > 0.01) {
        // Mid-turn: try again once it's flat
        if (tries < 20) {
          tries += 1;
          timer = setTimeout(measure, 250);
        }
        return;
      }
      tries = 0;
      const rem = parseFloat(getComputedStyle(document.documentElement).fontSize) || 16;
      const wide = page.offsetWidth >= 40 * rem;
      const pen = wide ? { width: 4.5 * rem, height: 3.25 * rem } : { width: 2.6 * rem, height: 1.9 * rem };
      const sticker = wide ? { width: 2.9 * rem, height: 2.9 * rem } : { width: 1.8 * rem, height: 1.8 * rem };
      const picks = fluffFillers(id, paper, skipKey ? skipKey.split(',') : []);
      const places = freePlaces({
        area: { x: 0.75 * rem, y: 0.75 * rem, width: page.offsetWidth - 1.5 * rem, height: page.offsetHeight - 1.5 * rem },
        taken: whatsOnThePage(page, fluff, box, scale),
        sizes: picks.map(({ kind }) => (kind === 'pen' ? pen : sticker)),
        gap: 0.75 * rem,
        apart: (wide ? 5 : 3) * rem,
        step: rem,
        seed: id,
      });
      const next = places.map(({ index, ...place }) => ({ ...place, ...picks[index] }));
      const key = JSON.stringify(next);
      if (key !== last) {
        last = key;
        setFillers(next);
      }
    };
    // Once things settle: pictures arrive one after another
    const schedule = () => {
      clearTimeout(timer);
      timer = setTimeout(measure, 150);
    };
    const observer = new ResizeObserver(schedule);
    observer.observe(page);
    // A picture arriving can change what's on the page without changing its size
    page.addEventListener('load', schedule, true);
    return () => {
      observer.disconnect();
      clearTimeout(timer);
      page.removeEventListener('load', schedule, true);
    };
  }, [fluffRef, id, paper, skipKey]);
  return fillers;
}

/**
 * The little things round a page (25 Dec 2026, the user's wish: "all the pages need more of this
 * fluff. not moving anything just adding more little things that look pretty around the pages"):
 * pen doodles drawn on the paper and stickers stuck on, in the page's margins and in the empty
 * places between what's on it, behind everything, the same each visit (utils/scrapbook/scrapbook.js
 * pageFluff and fluffFillers). `skip` names what the page has drawn on it already. Decorative:
 * hidden from screen readers.
 */
function PageFluff({ id, paper, skip = [] }) {
  const ref = useRef(null);
  const skipKey = skip.join(',');
  const bits = pageFluff(id, paper, skip);
  const fillers = useFillers(ref, id, paper, skipKey);
  return (
    <span ref={ref} className='scrap-fluff' aria-hidden='true' data-page-fluff=''>
      {bits.map(({ spot, kind, name, tilt }) => (
        <Doodle key={spot} name={name} className='scrap-fluff-bit' data-spot={spot} data-kind={kind} pen={1.4} style={{ rotate: `${tilt.toFixed(1)}deg` }} />
      ))}
      {fillers.map(({ x, y, width, height, kind, name, tilt }, i) => (
        <Doodle
          key={`filler-${i}`}
          name={name}
          className='scrap-fluff-bit'
          data-filler=''
          data-kind={kind}
          pen={1.4}
          style={{ left: `${Math.round(x)}px`, top: `${Math.round(y)}px`, width: `${Math.round(width)}px`, height: `${Math.round(height)}px`, rotate: `${tilt.toFixed(1)}deg` }}
        />
      ))}
    </span>
  );
}

export default memo(PageFluff);
