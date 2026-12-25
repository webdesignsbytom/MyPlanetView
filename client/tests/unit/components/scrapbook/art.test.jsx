// The scrapbook page's art (src/components/scrapbook/art/; 15 Dec 2026, the user's wish: "random art
// work, stuck in images"): pen doodles and stickers, washi tape, a postmark, a postage stamp, a
// scrap of the map and the binder's rings. All of it decorative.
import React from 'react';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import BinderRings from '@/components/scrapbook/art/BinderRings';
import Doodle from '@/components/scrapbook/art/Doodle';
import MapScrap from '@/components/scrapbook/art/MapScrap';
import PageFluff from '@/components/scrapbook/art/PageFluff';
import PostageStamp from '@/components/scrapbook/art/PostageStamp';
import Postmark from '@/components/scrapbook/art/Postmark';
import Tape from '@/components/scrapbook/art/Tape';
import { DOODLES, DOODLE_NAMES } from '@/components/scrapbook/art/doodleArt';
import { stampModelFor } from '@/utils/scrapbook/stampModel';
import { scrapDrawing } from '@/utils/scrapbook/mapScrap';

const STYLES = readFileSync(path.resolve(import.meta.dirname, '../../../../src/styles/scrapbook.css'), 'utf8');

describe('Doodle', () => {
  it('draws every doodle, hidden from screen readers, its pen lines the same width at any size', () => {
    for (const name of DOODLE_NAMES) {
      const { container, unmount } = render(<Doodle name={name} pen={1.5} />);
      const svg = container.querySelector('svg');
      expect(svg.getAttribute('data-doodle')).toBe(name);
      expect(svg.getAttribute('aria-hidden')).toBe('true');
      expect(svg.getAttribute('viewBox')).toBe(DOODLES[name].box);
      expect(svg.querySelectorAll('path, circle').length).toBeGreaterThan(0);
      for (const line of svg.querySelectorAll('[stroke="currentColor"]')) {
        expect(line.getAttribute('vector-effect')).toBe('non-scaling-stroke');
        expect(line.getAttribute('stroke-width')).toBe('1.5');
      }
      unmount();
    }
  });

  it('colours its stickers with tones the page’s stylesheet has, never a colour of its own', () => {
    const tones = new Set();
    for (const art of Object.values(DOODLES)) for (const part of [...(art.shapes || []), ...(art.accents || [])]) tones.add(part.tone);
    expect(tones.size).toBeGreaterThan(5);
    for (const tone of tones) expect(STYLES).toContain(`.art-${tone}`);
    const { container } = render(<Doodle name='rose' />);
    for (const shape of container.querySelectorAll('path[class]')) {
      expect(shape.getAttribute('class')).toMatch(/^(art-line )?art-[a-z-]+$/);
      expect(shape.getAttribute('fill') || 'none').not.toMatch(/#|rgb/);
    }
  });

  it('draws nothing for a name it doesn’t know', () => {
    const { container } = render(<Doodle name='unicorn' />);
    expect(container.innerHTML).toBe('');
  });
});

describe('Tape', () => {
  it('is a strip in its tone and pattern', () => {
    const { container } = render(<Tape tone='blush' pattern='gingham' className='x' style={{ '--turn': '4deg' }} />);
    const tape = container.querySelector('.scrap-tape');
    expect(tape.getAttribute('aria-hidden')).toBe('true');
    expect(tape.getAttribute('data-tone')).toBe('blush');
    expect(tape.getAttribute('data-pattern')).toBe('gingham');
    expect(tape.classList.contains('x')).toBe(true);
    expect(tape.style.getPropertyValue('--turn')).toBe('4deg');
  });
});

describe('Postmark', () => {
  it('franks the place round its ring and the day in its middle', () => {
    const { container } = render(<Postmark place='France' day='12 Apr 2019' />);
    const svg = container.querySelector('[data-postmark]');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.querySelector('textPath').textContent).toBe('FRANCE');
    expect(svg.querySelector('textPath').hasAttribute('textLength')).toBe(false);
    expect([...svg.querySelectorAll(':scope > g > text')].slice(1).map((t) => t.textContent)).toEqual(['12 Apr', '2019']);
  });

  it('squeezes a long name to fit its ring, and copes with no day', () => {
    const { container } = render(<Postmark place='Bosnia and Herzegovina' day={null} />);
    expect(container.querySelector('textPath').getAttribute('textLength')).toBe('84');
    expect([...container.querySelectorAll(':scope svg > g > text')].slice(1).map((t) => t.textContent)).toEqual(['', '']);
  });

  it('gives each postmark its own arc, so two on a page never share one', () => {
    const { container } = render(
      <>
        <Postmark place='France' day='1 May 2020' />
        <Postmark place='Italy' day='2 May 2020' />
      </>
    );
    const ids = [...container.querySelectorAll('defs path')].map((p) => p.id);
    expect(new Set(ids).size).toBe(2);
    for (const [i, textPath] of [...container.querySelectorAll('textPath')].entries()) expect(textPath.getAttribute('href')).toBe(`#${ids[i]}`);
  });
});

describe('PostageStamp', () => {
  // 25 Dec 2026, the user: "replace all the stamps with posters like that": the place's most
  // famous landmark model, never its travel poster
  it('has the place’s most famous model as its picture and its name along its foot', () => {
    const { container } = render(<PostageStamp code='FR' place='France' />);
    const stamp = container.querySelector('[data-postage-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.getAttribute('data-postage-stamp')).toBe('Eiffel Tower');
    expect(stamp.querySelector('source')).toBeNull();
    expect(stamp.querySelector('img').getAttribute('src')).toBe(stampModelFor('FR').url);
    expect(stamp.querySelector('img').getAttribute('loading')).toBe('lazy');
    expect(stamp.querySelector('.scrap-postage-name').textContent).toBe('France');
  });

  it('has mountains drawn on it for a place with no poster', () => {
    const { container } = render(<PostageStamp code='ZZ' place='Nowhere' loading='eager' />);
    expect(container.querySelector('[data-postage-stamp]').getAttribute('data-postage-stamp')).toBe('');
    expect(container.querySelector('img')).toBeNull();
    expect(container.querySelector('[data-stamp-scene="mountains"]')).toBeTruthy();
  });
});

describe('MapScrap', () => {
  it('is the place’s outline in its pastel, with a pin where the landmark stands', () => {
    const { container } = render(<MapScrap code='FR' latitude={48.8584} longitude={2.2945} />);
    const scrap = container.querySelector('[data-map-scrap]');
    expect(scrap.getAttribute('data-map-scrap')).toBe('FR');
    expect(scrap.getAttribute('aria-hidden')).toBe('true');
    const { box, paths } = scrapDrawing('FR', 48.8584, 2.2945);
    expect(scrap.querySelector('svg').getAttribute('viewBox')).toBe(box.join(' '));
    expect(scrap.querySelectorAll('.scrap-map-land path')).toHaveLength(paths.length);
    expect(scrap.querySelector('.scrap-map-land').getAttribute('class')).toMatch(/fill-/);
    expect(scrap.querySelector('[data-map-scrap-pin]')).toBeTruthy();
  });

  // 17 Dec 2026, the user's report: Bali was a jagged polygon drawn big. Fetched only once the
  // card nears the screen, so a long scrapbook page doesn't fetch every place at once.
  it('draws a small place’s detailed outline once its card is near the screen, a big country’s usual one', async () => {
    const away = render(<MapScrap code='JM' near={false} />);
    await new Promise((resolve) => setTimeout(resolve, 50));
    expect(away.container.querySelector('[data-map-scrap]').getAttribute('data-outline-detail')).toBe('usual');
    away.rerender(<MapScrap code='JM' near />);
    await waitFor(() => expect(away.container.querySelector('[data-map-scrap]').getAttribute('data-outline-detail')).toBe('detailed'), { timeout: 5000 });
    const france = render(<MapScrap code='FR' />);
    expect(france.container.querySelector('[data-map-scrap]').getAttribute('data-outline-detail')).toBe('usual');
  });

  it('has no pin without a position, and is nothing for a place with no outline', () => {
    const { container } = render(<MapScrap code='FR' />);
    expect(container.querySelector('[data-map-scrap-pin]')).toBeNull();
    const pole = render(<MapScrap code='XN' latitude={90} longitude={0} />);
    expect(pole.container.innerHTML).toBe('');
  });
});

describe('BinderRings', () => {
  // 25 Dec 2026, the user's wish: "have the metal parts taken out and just leave the holes", the
  // holes "the pagess background colour"
  it('are three holes, hidden from screen readers, the page’s ground showing through, no metal rings', () => {
    const { container } = render(<BinderRings />);
    expect(container.querySelector('.scrap-rings').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelectorAll('.scrap-ring')).toHaveLength(3);
    const holes = container.querySelectorAll('.scrap-ring > .scrap-ring-hole');
    expect(holes).toHaveLength(3);
    for (const hole of holes) expect(hole.classList.contains('atlas-leather')).toBe(true);
    expect(container.querySelector('svg, path')).toBeNull();
  });
});

// 25 Dec 2026, the user: "all the pages need more of this fluff. not moving anything just adding
// more little things that look pretty around the pages. you can make new things"
describe('PageFluff', () => {
  const restore = [];
  // A page laid out 1000 by 800, with its words in a block from (100, 100) to (700, 600)
  function layOut() {
    const box = (x, y, width, height) => ({ x, y, left: x, top: y, width, height, right: x + width, bottom: y + height });
    const place = (element) => {
      if (element.tagName === 'ARTICLE') return box(0, 0, 1000, 800);
      if (element.classList?.contains('words')) return box(100, 100, 600, 500);
      if (element.hasAttribute?.('data-spot')) return box(10 + 100 * 'top-a top-b top-c end-a end-b bottom-a bottom-b bottom-c'.split(' ').indexOf(element.getAttribute('data-spot')), 8, 40, 30);
      return box(0, 0, 0, 0);
    };
    for (const proto of [HTMLElement.prototype, SVGElement.prototype]) {
      const before = Object.getOwnPropertyDescriptor(proto, 'getBoundingClientRect');
      Object.defineProperty(proto, 'getBoundingClientRect', { configurable: true, value() { return place(this); } });
      restore.push(() => (before ? Object.defineProperty(proto, 'getBoundingClientRect', before) : delete proto.getBoundingClientRect));
    }
    for (const [name, size] of [['offsetWidth', 1000], ['offsetHeight', 800]]) {
      const before = Object.getOwnPropertyDescriptor(HTMLElement.prototype, name);
      Object.defineProperty(HTMLElement.prototype, name, { configurable: true, get() { return this.tagName === 'ARTICLE' ? size : 0; } });
      restore.push(() => Object.defineProperty(HTMLElement.prototype, name, before));
    }
    vi.stubGlobal('ResizeObserver', class {
      constructor(callback) { this.callback = callback; }
      observe() { setTimeout(() => this.callback([]), 0); }
      disconnect() {}
    });
  }
  afterEach(() => {
    while (restore.length) restore.pop()();
    vi.unstubAllGlobals();
  });

  it('draws or sticks a thing in each spot round a page’s edges, none twice, hidden from screen readers', () => {
    const { container } = render(<PageFluff id='lm-eiffel' paper='kraft' skip={['sun', 'plane']} />);
    const fluff = container.querySelector('[data-page-fluff]');
    expect(fluff.getAttribute('aria-hidden')).toBe('true');
    const bits = [...fluff.querySelectorAll('[data-spot]')];
    expect(bits.map((bit) => bit.getAttribute('data-spot'))).toEqual(['top-a', 'top-b', 'top-c', 'end-a', 'end-b', 'bottom-a', 'bottom-b', 'bottom-c']);
    const names = bits.map((bit) => bit.getAttribute('data-doodle'));
    expect(new Set(names).size).toBe(8);
    expect(names).not.toContain('sun');
    expect(names).not.toContain('plane');
    for (const bit of bits) expect(bit.style.rotate).toMatch(/^-?\d+(\.\d)?deg$/);
    // Nothing more until the page is laid out (jsdom lays nothing out)
    expect(fluff.querySelectorAll('[data-filler]')).toHaveLength(0);
  });

  it('fills the empty places on a laid-out page, inside it and over nothing on it', async () => {
    layOut();
    const { container } = render(
      <article>
        <PageFluff id='lm-eiffel' paper='kraft' />
        <p className='words'>Words on the page</p>
      </article>,
    );
    await vi.waitFor(() => expect(container.querySelectorAll('[data-filler]').length).toBeGreaterThan(3));
    const fillers = [...container.querySelectorAll('[data-filler]')];
    const edges = [...container.querySelectorAll('[data-spot]')].map((bit) => bit.getAttribute('data-doodle'));
    for (const filler of fillers) {
      const [x, y, width, height] = ['left', 'top', 'width', 'height'].map((side) => parseFloat(filler.style[side]));
      expect(x).toBeGreaterThanOrEqual(0);
      expect(y).toBeGreaterThanOrEqual(0);
      expect(x + width).toBeLessThanOrEqual(1000);
      expect(y + height).toBeLessThanOrEqual(800);
      const clear = x + width <= 100 || x >= 700 || y + height <= 100 || y >= 600;
      expect(clear, `${filler.getAttribute('data-doodle')} at ${x}, ${y}`).toBe(true);
      expect(edges).not.toContain(filler.getAttribute('data-doodle'));
    }
  });
});
