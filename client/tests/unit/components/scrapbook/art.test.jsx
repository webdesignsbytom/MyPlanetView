// The scrapbook page's art (src/components/scrapbook/art/; 15 Dec 2026, the user's wish: "random art
// work, stuck in images"): pen doodles and stickers, washi tape, a postmark, a postage stamp, a
// scrap of the map and the binder's rings. All of it decorative.
import React from 'react';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import BinderRings from '@/components/scrapbook/art/BinderRings';
import Doodle from '@/components/scrapbook/art/Doodle';
import MapScrap from '@/components/scrapbook/art/MapScrap';
import PostageStamp from '@/components/scrapbook/art/PostageStamp';
import Postmark from '@/components/scrapbook/art/Postmark';
import Tape from '@/components/scrapbook/art/Tape';
import { DOODLES, DOODLE_NAMES } from '@/components/scrapbook/art/doodleArt';
import { posterUrl, postersFor } from '@/utils/map/posterData';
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
  it('has the place’s travel poster as its picture and its name along its foot', () => {
    const poster = postersFor('FR')[0];
    const { container } = render(<PostageStamp code='FR' place='France' />);
    const stamp = container.querySelector('[data-postage-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.getAttribute('data-postage-stamp')).toBe(poster.name);
    expect(stamp.querySelector('source').getAttribute('srcset')).toBe(posterUrl(poster.name, 'avif'));
    expect(stamp.querySelector('img').getAttribute('src')).toBe(posterUrl(poster.name, 'webp'));
    expect(stamp.querySelector('img').getAttribute('loading')).toBe('lazy');
    expect(stamp.querySelector('.scrap-postage-name').textContent).toBe('France');
  });

  it('has mountains drawn on it for a place with no poster', () => {
    const { container } = render(<PostageStamp code='ZZ' place='Nowhere' loading='eager' />);
    expect(container.querySelector('[data-postage-stamp]').getAttribute('data-postage-stamp')).toBe('');
    expect(container.querySelector('img')).toBeNull();
    expect(container.querySelector('[data-doodle="mountains"]')).toBeTruthy();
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
  it('are three rings, hidden from screen readers, each with its own metal', () => {
    const { container } = render(<BinderRings />);
    expect(container.querySelector('.scrap-rings').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelectorAll('.scrap-ring')).toHaveLength(3);
    const ids = [...container.querySelectorAll('linearGradient')].map((g) => g.id);
    expect(new Set(ids).size).toBe(3);
  });
});
