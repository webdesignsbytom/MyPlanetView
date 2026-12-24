import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import CountryStamp from '@/components/common/CountryStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import { PLANE_ICON } from '@/utils/data/svgIcons';

// 19 Dec 2026, the user's wish: "country stamps from the loading map page" on the passport's top
describe('CountryStamp', () => {
  it('draws the loading screen’s stamp for a country, in the poster look, hidden from screen readers', () => {
    const { container } = render(<CountryStamp id='stamp-fr' code='FR' rotate={6} className='w-40' data-test-stamp='' />);
    const svg = container.querySelector('svg');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('class')).toContain('poster-look');
    expect(svg.getAttribute('class')).toContain('w-40');
    expect(svg.hasAttribute('data-test-stamp')).toBe(true);
    expect(svg.textContent).toContain('PARIS');
    // Its words' arc named from its id, and the stamp turned as asked
    expect(svg.querySelector('defs path').id).toBe('stamp-fr-arc');
    expect(svg.querySelector('g[transform]').getAttribute('transform')).toContain('rotate(6)');
  });

  it('takes the ink asked for, else the loading screen’s', () => {
    const asked = render(<CountryStamp id='stamp-eg' code='EG' ink='green' />).container;
    expect(asked.querySelector('.stroke-poster-green')).not.toBeNull();
    const own = LOADING_STAMPS.find((stamp) => stamp.code === 'EG').loadingInk;
    const loading = render(<CountryStamp id='stamp-eg-2' code='EG' />).container;
    expect(loading.querySelector(`.stroke-poster-${own === 'deep' ? 'red-deep' : own}`)).not.toBeNull();
  });

  it('draws nothing for a country with no stamp', () => {
    const { container } = render(<CountryStamp id='stamp-xx' code='XX' />);
    expect(container.innerHTML).toBe('');
  });

  // 24 Dec 2026, the user's wish: "i like the thicker borders you can make it the standard"
  it('draws every shape’s two borders a little thicker: the outer 5.5, the inner 2.5', () => {
    for (const stamp of LOADING_STAMPS) {
      const { container, unmount } = render(<CountryStamp id={`stamp-${stamp.code}`} code={stamp.code} />);
      const outer = container.querySelectorAll('[data-stamp-border="outer"]');
      const inner = container.querySelectorAll('[data-stamp-border="inner"]');
      expect(outer, stamp.code).toHaveLength(1);
      expect(inner, stamp.code).toHaveLength(1);
      expect(outer[0].getAttribute('stroke-width'), stamp.code).toBe('5.5');
      expect(inner[0].getAttribute('stroke-width'), stamp.code).toBe('2.5');
      unmount();
    }
  });

  // 24 Dec 2026, the user's word: the stamps' little planes "look like sharks not planes"
  it('draws its little planes as the site’s plane icon', () => {
    // Paris's hexagon: a plane either side
    const { container } = render(<CountryStamp id='stamp-fr' code='FR' />);
    const planes = [...container.querySelectorAll('[data-stamp-plane]')];
    expect(planes).toHaveLength(2);
    for (const plane of planes) expect(plane.querySelector('path').getAttribute('d')).toBe(PLANE_ICON.paths[0]);
    // Turned apart, each about 15 units across round its own place
    expect(planes[0].getAttribute('transform')).toBe('translate(-78 14) rotate(-30) scale(0.026) translate(-288 -256)');
    expect(planes[1].getAttribute('transform')).toContain('rotate(30)');
  });

  // 24 Dec 2026, the user's word: "with the damaged/worn effect, never effect the name of the
  // places or the dates on the stamps"
  it('marks every place’s name and date, and only those, to be kept whole when printed worn', () => {
    for (const stamp of LOADING_STAMPS) {
      const { container, unmount } = render(<CountryStamp id={`keep-${stamp.code}`} code={stamp.code} />);
      // The place, the country, the date, an airport's own name; the country's own name in its tspan
      const names = [stamp.place, stamp.country, stamp.date, ...(stamp.lines ?? []), / AIRPORT$/.test(stamp.word ?? '') ? stamp.word : null].filter(Boolean);
      const texts = [...container.querySelectorAll('text')];
      for (const text of texts) {
        const name = names.includes(text.textContent) || Boolean(text.querySelector('[data-own-name]'));
        expect(text.getAttribute('data-stamp-keep'), `${stamp.code}: ${text.textContent}`).toBe(name ? (text.textContent === stamp.date ? 'date' : 'place') : null);
      }
      expect(texts.filter((text) => text.hasAttribute('data-stamp-keep')).map((text) => text.textContent), stamp.code).toContain(stamp.place);
      unmount();
    }
  });

  // 24 Dec 2026, the user's wish: "apply the stamp changes from the dev page site wide"
  it('prints worn through its own filter, its places’ names and dates outside the wear; clean when asked', () => {
    const { container, unmount } = render(<CountryStamp id='stamp-fr' code='FR' />);
    const wear = container.querySelector('[data-stamp-wear]');
    expect(wear.getAttribute('filter')).toMatch(/^url\(#stamp-fr-arc-worn-\d+\)$/);
    expect(container.querySelector(`filter${wear.getAttribute('filter').slice(4, -1)}`)).not.toBeNull();
    // The borders, the planes and ARRIVAL worn; the country, the date and PARIS not
    expect(wear.querySelector('[data-stamp-border="outer"]')).not.toBeNull();
    expect(wear.querySelectorAll('[data-stamp-plane]')).toHaveLength(2);
    expect([...wear.querySelectorAll('text')].map((t) => t.textContent)).toEqual(['ARRIVAL']);
    expect([...container.querySelectorAll('[data-stamp-keep]')].map((t) => t.textContent)).toEqual(['REPUBLIQUE FRANCAISE', '07.07.2017', 'PARIS']);
    expect(wear.querySelector('[data-stamp-keep]')).toBeNull();
    unmount();
    expect(render(<CountryStamp id='clean' code='FR' worn={false} />).container.querySelector('[data-stamp-wear], filter')).toBeNull();
  });

  it('wears every stamp its own way, the same every time', () => {
    const seeds = LOADING_STAMPS.map((stamp) => {
      const { container, unmount } = render(<CountryStamp id={`seed-${stamp.code}`} code={stamp.code} />);
      const seed = container.querySelector('[data-stamp-wear]').getAttribute('data-stamp-wear');
      unmount();
      return seed;
    });
    expect(new Set(seeds).size).toBeGreaterThan(3);
    const again = render(<CountryStamp id='again' code={LOADING_STAMPS[0].code} />).container;
    expect(again.querySelector('[data-stamp-wear]').getAttribute('data-stamp-wear')).toBe(seeds[0]);
  });
});
