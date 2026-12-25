import React from 'react';
import { flushSync } from 'react-dom';
import { createRoot } from 'react-dom/client';
// Components
import StampScene from './StampScene';

/**
 * A postage stamp's scene (StampScene) as SVG markup, for a canvas to draw (a postcard's stamp,
 * utils/postcards/postcardStamp.js): `{ viewBox, inner }`, its drawing's elements with their tone
 * classes (s-0…s-hi, s-gold, s-line-…). Drawn off the page in a root of its own, never during a
 * render. Null with no document.
 */
export function sceneMarkup(name) {
  if (typeof document === 'undefined') return null;
  const box = document.createElement('div');
  const root = createRoot(box);
  try {
    flushSync(() => root.render(<StampScene name={name} />));
    const svg = box.querySelector('svg');
    return svg ? { viewBox: svg.getAttribute('viewBox'), inner: svg.innerHTML } : null;
  } finally {
    root.unmount();
  }
}
