import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import Postmark from '@/components/common/Postmark';

describe('Postmark', () => {
  it('sets its words on its own arcs, with a plane and wavy lines', () => {
    const { container } = render(<Postmark id='mark' top='TRAVEL' bottom='GUIDE' waves className='postmark-red' data-mark='' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('viewBox')).toBe('0 0 300 200');
    expect(svg.getAttribute('class')).toBe('postmark-red');
    expect(svg.hasAttribute('data-mark')).toBe(true);
    expect([...svg.querySelectorAll('textPath')].map((path) => [path.getAttribute('href'), path.textContent])).toEqual([
      ['#mark-top', 'TRAVEL'],
      ['#mark-bottom', 'GUIDE'],
    ]);
    expect(svg.querySelector('#mark-top')).toBeTruthy();
    expect(svg.querySelector('#mark-bottom')).toBeTruthy();
    // Two rings and four wavy lines; the plane drawn in the middle
    expect(svg.querySelectorAll('circle')).toHaveLength(2);
    expect(svg.querySelectorAll('g[stroke] path')).toHaveLength(4);
    expect(svg.querySelector('g[transform] svg path')).toBeTruthy();
  });

  it('can be round with no lines, mountains in the middle and a long word set smaller', () => {
    const { container } = render(<Postmark id='name' top='MY PLANET' bottom='VIEW' middle='mountains' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('viewBox')).toBe('0 0 200 200');
    expect(svg.querySelectorAll('g[stroke] path')).toHaveLength(0);
    expect(svg.querySelector('g[transform]')).toBeNull();
    // The sun over the peaks, beside the two rings
    expect(svg.querySelectorAll('circle')).toHaveLength(3);
    expect(svg.querySelector('g[font-size]').getAttribute('font-size')).toBe('19');
  });

  // The slideshow's end card (19 Dec 2026, the user's design): no words, lines to the left
  it('can have no words, its lines to its left and a drawing of its own in the middle, drawn bigger', () => {
    const { container } = render(<Postmark id='end' waves='left' thinRing middle={<rect data-own='' x='68' y='68' width='64' height='64' />} />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('viewBox')).toBe('-100 0 300 200');
    expect(svg.querySelectorAll('textPath')).toHaveLength(0);
    expect(svg.querySelector('defs')).toBeNull();
    // The rings close together (the end card's thin ring), four lines running off to the left
    expect([...svg.querySelectorAll('circle')].map((c) => c.getAttribute('r'))).toEqual(['84', '72']);
    const waves = [...svg.querySelectorAll('g[stroke] path')];
    expect(waves).toHaveLength(4);
    expect(waves[0].getAttribute('d')).toMatch(/^M 14 70 q -7\.5/);
    // Its own drawing, half as big again
    expect(svg.querySelector('g[transform*="scale(1.5)"] rect[data-own]')).toBeTruthy();
  });

  // The guides' index's "Bon voyage" and "All aboard" (20 Dec 2026, the user's wishes)
  it('can have a ship or a train in the middle, upright, round its centre', () => {
    for (const [middle, width, height] of [['ship', 58, 46], ['train', 40, 46]]) {
      const { container } = render(<Postmark id={middle} top='ALL' bottom='ABOARD' middle={middle} />);
      const icon = container.querySelector('svg svg');
      expect([icon.getAttribute('width'), icon.getAttribute('height')]).toEqual([String(width), String(height)]);
      expect(Number(icon.getAttribute('x')) + width / 2).toBe(100);
      expect(Number(icon.getAttribute('y')) + height / 2).toBe(100);
      // Not the plane's tilt
      expect(container.querySelector('g[transform] svg')).toBeNull();
      expect(icon.querySelector('path').getAttribute('d')).toBeTruthy();
    }
  });

  // The FAQ's (20 Dec 2026, the user's wish: its stamps were all planes)
  it('can have a compass rose or a globe in the middle, round its centre', () => {
    const { container: compass } = render(<Postmark id='c' top='QUESTIONS' bottom='ANSWERED' middle='compass' />);
    const rose = compass.querySelector('[data-postmark-middle="compass"]');
    expect(rose.getAttribute('fill')).toBe('currentColor');
    expect(rose.querySelectorAll('path')).toHaveLength(2);
    expect(compass.querySelector('g[transform] svg')).toBeNull();
    const { container: globe } = render(<Postmark id='g' top='TRAVEL' bottom='GUIDE' middle='globe' />);
    const world = globe.querySelector('[data-postmark-middle="globe"]');
    expect(world.getAttribute('stroke')).toBe('currentColor');
    expect([world.querySelector('circle').getAttribute('cx'), world.querySelector('circle').getAttribute('cy')]).toEqual(['100', '100']);
    expect(world.querySelector('ellipse')).not.toBeNull();
  });

  // The challenges page's "First place" (21 Dec 2026)
  it('can have a medal on its ribbon in the middle, inside the inner ring', () => {
    const { container } = render(<Postmark id='m' top='FIRST' bottom='PLACE' middle='medal' />);
    const medal = container.querySelector('[data-postmark-middle="medal"]');
    expect(medal.getAttribute('fill')).toBe('currentColor');
    // Two ribbon strips and a star, and the ring round it
    expect(medal.querySelectorAll('path')).toHaveLength(3);
    const ring = medal.querySelector('circle');
    expect([ring.getAttribute('cx'), ring.getAttribute('fill')]).toEqual(['100', 'none']);
    // Within the inner ring (50 from the middle)
    expect(Number(ring.getAttribute('cy')) + Number(ring.getAttribute('r'))).toBeLessThan(150);
  });

  it('draws its lines to the right with waves="right", as with true', () => {
    const { container } = render(<Postmark id='r' waves='right' middle='mountains' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('viewBox')).toBe('0 0 300 200');
    expect(svg.querySelector('g[stroke] path').getAttribute('d')).toMatch(/^M 186 70 q 7\.5/);
  });

  // 24 Dec 2026, the user's wish: "just the outside round border of these and only these 1 half
  // thicker", then "at lest another 1/2 wider"
  it('draws its outer ring 11.25 thick, grown outward so the words keep their room; thinRing keeps the first ring', () => {
    const ringsOf = (container) => [...container.querySelectorAll('g[stroke] > circle')].map((c) => c.getAttribute('stroke-width'));
    const { container, unmount } = render(<Postmark id='mark' top='SAFE' bottom='TRAVELS' />);
    expect(ringsOf(container)).toEqual(['11.25', '2.5']);
    const outer = container.querySelector('[data-postmark-ring="outer"]');
    // Its inside edge where the 7.5 ring's was (84 less half of 7.5)
    expect(Number(outer.getAttribute('r')) - 11.25 / 2).toBe(84 - 7.5 / 2);
    unmount();
    const thin = render(<Postmark id='mark' top='WELCOME' bottom='ABOARD' thinRing />).container;
    expect(ringsOf(thin)).toEqual(['5', '2.5']);
    expect(thin.querySelector('[data-postmark-ring="outer"]').getAttribute('r')).toBe('84');
  });

  // 24 Dec 2026, the user's word: a worn print never loses a bit of a place's name or a date
  it('marks a line that is a date or a place’s name to be kept whole when printed worn, and none unasked', () => {
    const kept = (props) => [...render(<Postmark id='mark' {...props} />).container.querySelectorAll('[data-stamp-keep]')].map((text) => [text.textContent, text.dataset.stampKeep]);
    expect(kept({ top: 'DECEMBER', bottom: 'BEST TIME', keep: { top: 'date' } })).toEqual([['DECEMBER', 'date']]);
    expect(kept({ top: 'BON', bottom: 'VOYAGE' })).toEqual([]);
  });

  // 24 Dec 2026, the user's wish: "apply the stamp changes from the dev page site wide": the pages'
  // postmarks printed worn, the thin-ringed ones clean
  it('prints the pages’ postmarks worn through their own filter, but never a kept line; thin-ringed ones clean', () => {
    const { container, unmount } = render(<Postmark id='month' top='DECEMBER' bottom='BEST TIME' keep={{ top: 'date' }} />);
    const wear = container.querySelector('[data-stamp-wear]');
    expect(wear.getAttribute('filter')).toBe('url(#month-worn)');
    expect(container.querySelector('filter#month-worn feTurbulence')).not.toBeNull();
    // The rings, the other line and the middle worn; the month not
    expect(wear.querySelector('[data-postmark-ring="outer"]')).not.toBeNull();
    expect([...wear.querySelectorAll('textPath')].map((t) => t.textContent)).toEqual(['BEST TIME']);
    const month = container.querySelector('[data-stamp-keep="date"]');
    expect(month.textContent).toBe('DECEMBER');
    expect(month.closest('[data-stamp-wear]')).toBeNull();
    unmount();
    expect(render(<Postmark id='welcome' top='WELCOME' bottom='ABOARD' thinRing />).container.querySelector('[data-stamp-wear], filter')).toBeNull();
    expect(render(<Postmark id='clean' top='BON' bottom='VOYAGE' worn={false} />).container.querySelector('[data-stamp-wear], filter')).toBeNull();
  });
});
