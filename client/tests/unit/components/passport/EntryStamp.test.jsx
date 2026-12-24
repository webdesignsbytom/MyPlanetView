import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import EntryStamp from '@/components/passport/EntryStamp';
import { stampLook } from '@/utils/passport/passportBook';

const texts = (container) => [...container.querySelectorAll('text')].map((t) => t.textContent);

describe('EntryStamp', () => {
  it('says the country was entered, with its name in capitals and the date', () => {
    const { container } = render(<EntryStamp countryCode='FR' status='VISITED' enteredOn='2019-04-12' />);
    expect(texts(container)).toEqual(['MY PLANET VIEW · ADMITTED', 'FRANCE', '12 APR 2019']);
  });

  // 19 Dec 2026, the user's wish: a country guide's stamp is this one, its greeting in the day's place
  it('takes words in place of the day, shrunk to fit, and an ink of its own', () => {
    const { container } = render(<EntryStamp countryCode='AO' foot='OLÁ · BEM-VINDO' inkClass='guide-stamp-ink' />);
    expect(texts(container)).toEqual(['MY PLANET VIEW · ENTRY', 'OLÁ · BEM-VINDO', 'ANGOLA']);
    expect(container.querySelector('svg').getAttribute('class')).toContain('guide-stamp-ink');
    expect(container.querySelector('svg').getAttribute('class')).not.toContain(stampLook('entry-AO').ink);
    const foot = container.querySelector('[data-stamp-foot]');
    expect(foot.getAttribute('font-size')).toBe('15');
    const long = render(<EntryStamp countryCode='AG' foot='WADADLI · ANTIGUA · BARBUDA' />).container.querySelector('[data-stamp-foot]');
    expect(Number(long.getAttribute('font-size'))).toBeCloseTo(+(236 / (27 * 0.74)).toFixed(2), 2);
    // Without them, the day's line and the passport's ink, as ever
    const plain = render(<EntryStamp countryCode='AO' enteredOn='2019-04-12' />).container;
    expect(plain.querySelector('[data-stamp-foot]')).toBeNull();
    expect(plain.querySelector('svg').getAttribute('class')).toContain(stampLook('entry-AO').ink);
  });

  it('is a residence stamp for a country lived in', () => {
    const { container } = render(<EntryStamp countryCode='FR' status='LIVED' enteredOn='2019-04-12' />);
    expect(texts(container)[0]).toBe('MY PLANET VIEW · RESIDENT');
  });

  it('is a plain entry stamp for a country only stamped from photos', () => {
    const { container } = render(<EntryStamp countryCode='FR' status={null} enteredOn={null} />);
    expect(texts(container)).toEqual(['MY PLANET VIEW · ENTRY', 'FRANCE', 'DATE NOT KNOWN']);
  });

  it('sets a short name at the largest size and shrinks a long one to fit', () => {
    const short = render(<EntryStamp countryCode='FR' status='VISITED' />).container.querySelectorAll('text')[1];
    expect(short.getAttribute('font-size')).toBe('28');
    const long = render(<EntryStamp countryCode='CF' status='VISITED' />).container.querySelectorAll('text')[1];
    expect(long.textContent).toBe('CENTRAL AFRICAN REPUBLIC');
    // Fitted between the laurel sprigs (160 across, 24 Dec 2026), the whole band without them
    expect(Number(long.getAttribute('font-size'))).toBeCloseTo(160 / (24 * 0.74), 5);
    const bare = render(<EntryStamp countryCode='CF' status='VISITED' laurels={false} />).container.querySelectorAll('text')[1];
    expect(Number(bare.getAttribute('font-size'))).toBeCloseTo(236 / (24 * 0.74), 5);
  });

  // 16 Dec 2026, the user's wish: "a little of the countries alphabet characters" on the stamps
  it('carries the country’s own name under its English one, tagged with its language', () => {
    const { container } = render(<EntryStamp countryCode='JP' status='VISITED' enteredOn='2019-04-12' />);
    expect(texts(container)).toEqual(['MY PLANET VIEW · ADMITTED', 'JAPAN', '日本', '12 APR 2019']);
    const own = container.querySelector('[data-own-name]');
    expect(own.getAttribute('lang')).toBe('ja');
    // Under the name, both in the band between the rules (40 to 96)
    const name = container.querySelectorAll('text')[1];
    const nameY = Number(name.getAttribute('y'));
    const ownY = Number(own.getAttribute('y'));
    expect(ownY).toBeGreaterThan(nameY);
    expect(nameY - Number(name.getAttribute('font-size')) * 0.7).toBeGreaterThan(40);
    expect(ownY).toBeLessThan(96);
  });

  it('sets the name a little smaller with its own name under it', () => {
    const name = render(<EntryStamp countryCode='JP' status='VISITED' />).container.querySelectorAll('text')[1];
    expect(name.getAttribute('font-size')).toBe('22');
  });

  it('writes Greek and German in capitals, and Arabic bigger, with no letter spacing to pull it apart', () => {
    const own = (code) => render(<EntryStamp countryCode={code} status='VISITED' />).container.querySelector('[data-own-name]');
    expect(own('GR').textContent).toBe('ΕΛΛΑΔΑ');
    expect(own('DE').textContent).toBe('DEUTSCHLAND');
    const egypt = own('EG');
    expect(egypt.textContent).toBe('مصر');
    expect(egypt.getAttribute('letter-spacing')).toBe('0');
    expect(Number(egypt.getAttribute('font-size'))).toBeGreaterThan(Number(own('JP').getAttribute('font-size')));
  });

  it('keeps a long own name within the stamp’s room', () => {
    const own = render(<EntryStamp countryCode='AE' status='VISITED' />).container.querySelector('[data-own-name]');
    expect(own.textContent).toBe('الإمارات العربية المتحدة');
    // Arabic is set 1.35 times the size of Japanese at most; a name this long, less
    expect(Number(own.getAttribute('font-size'))).toBeLessThan(16 * 1.35);
  });

  it('has no own name where it’s the English one, or the place has none', () => {
    for (const code of ['FR', 'AU', 'AQ']) expect(render(<EntryStamp countryCode={code} status='VISITED' />).container.querySelector('[data-own-name]'), code).toBeNull();
  });

  it('is decorative, tilted and inked as the country’s code decides', () => {
    const { tilt, ink } = stampLook('entry-JP');
    const svg = render(<EntryStamp countryCode='JP' status='VISITED' />).container.querySelector('svg');
    expect(svg.getAttribute('aria-hidden')).toBe('true');
    expect(svg.getAttribute('class')).toContain(ink);
    expect(svg.style.transform).toBe(`rotate(${tilt}deg)`);
  });

  // 24 Dec 2026, the user's word: "with the damaged/worn effect, never effect the name of the
  // places or the dates on the stamps"
  it('marks the names and the date to be kept whole when printed worn, never the heading or a greeting', () => {
    const kept = (container) => [...container.querySelectorAll('[data-stamp-keep]')].map((text) => [text.textContent, text.getAttribute('data-stamp-keep')]);
    expect(kept(render(<EntryStamp countryCode='GR' status='VISITED' enteredOn='2019-04-12' />).container)).toEqual([
      ['GREECE', 'place'],
      ['ΕΛΛΑΔΑ', 'place'],
      ['12 APR 2019', 'date'],
    ]);
    expect(kept(render(<EntryStamp countryCode='AO' foot='OLÁ · BEM-VINDO' />).container)).toEqual([['ANGOLA', 'place']]);
  });

  // 24 Dec 2026, the user's wish: "apply the stamp changes from the dev page site wide"
  it('prints worn through its own filter, the names and the date outside the wear; clean when asked', () => {
    const { container, unmount } = render(<EntryStamp countryCode='GR' status='VISITED' enteredOn='2019-04-12' />);
    const wear = container.querySelector('[data-stamp-wear]');
    expect(wear.getAttribute('filter')).toBe(`url(#${container.querySelector('filter').id})`);
    expect([...wear.querySelectorAll('text')].map((t) => t.textContent)).toEqual(['MY PLANET VIEW · ADMITTED']);
    expect(wear.querySelectorAll('rect')).toHaveLength(2);
    expect(wear.querySelector('[data-stamp-keep]')).toBeNull();
    unmount();
    // A guide's greeting is worn, its country not
    const guide = render(<EntryStamp countryCode='AO' foot='OLÁ · BEM-VINDO' />).container;
    expect([...guide.querySelectorAll('[data-stamp-wear] text')].map((t) => t.textContent)).toEqual(['MY PLANET VIEW · ENTRY', 'OLÁ · BEM-VINDO']);
    expect(render(<EntryStamp countryCode='FR' status='VISITED' enteredOn='2019-04-12' worn={false} />).container.querySelector('[data-stamp-wear], filter')).toBeNull();
  });

  // 24 Dec 2026, the user's wishes: "try the laurel sprigs on the stamps page", then "make them the
  // standard across the site"
  it('puts a laurel sprig either side of the name, worn with the rules, the name fitted between them', () => {
    const { container } = render(<EntryStamp countryCode='CF' status='VISITED' enteredOn='2021-03-08' />);
    const sprigs = [...container.querySelectorAll('[data-stamp-laurel]')];
    expect(sprigs.map((sprig) => sprig.dataset.stampLaurel)).toEqual(['left', 'right']);
    // The right one the left's mirror, the two either side of the middle, at three quarters of the
    // size first tried (the user's word: "make them smaller")
    expect(sprigs[0].getAttribute('transform')).toBe('translate(39 68) scale(0.75)');
    expect(sprigs[1].getAttribute('transform')).toBe('translate(241 68) scale(-0.75 0.75)');
    for (const sprig of sprigs) {
      expect(sprig.closest('[data-stamp-wear]')).not.toBeNull();
      // A stem and eleven leaves
      expect(sprig.querySelectorAll('path')).toHaveLength(12);
    }
    // A long name set smaller between them; `laurels` false leaves them off, the name its full room
    const sizeOf = (svg) => Number(svg.querySelector('[data-stamp-keep="place"]').getAttribute('font-size'));
    const plain = render(<EntryStamp countryCode='CF' status='VISITED' enteredOn='2021-03-08' laurels={false} />).container;
    expect(plain.querySelector('[data-stamp-laurel]')).toBeNull();
    expect(sizeOf(container)).toBeLessThan(sizeOf(plain));
    expect(sizeOf(container) * 'CENTRAL AFRICAN REPUBLIC'.length * 0.74).toBeLessThanOrEqual(160.01);
  });
});
