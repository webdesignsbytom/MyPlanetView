import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import CountryNameLabels from '@/components/map/CountryNameLabels';
import { COUNTRIES, COUNTRY_BY_CODE } from '@/utils/map/countries';
import { COUNTRY_LABEL_WIDTH } from '@/utils/map/countryStyle';
import { nameWidthEms } from '@/utils/map/labelWidth';
import { badgeRadius } from '@/utils/map/badges';

// The names' zoom steps (WorldMap's labelZoom) for the world view: a wide screen's (the user's
// screenshot, 14 Dec 2026, zoom 0.91) and a laptop's (pole to pole)
const WORLD_VIEW = 2 ** -0.25;
const LAPTOP_VIEW = 2 ** -0.5;
const usualSize = (zoom) => 10 / Math.sqrt(zoom) / Math.max(zoom / 4, 1);
const sizeOf = (text, zoom) => Number(text.getAttribute('font-size') ?? usualSize(zoom));
const CODE_BY_NAME = Object.fromEntries(COUNTRIES.map((country) => [country.name, country.code]));

const names = (props) => {
  const { container } = render(
    <svg>
      <CountryNameLabels visitsByCode={{}} {...props} />
    </svg>,
  );
  const group = container.querySelector('svg > g');
  const byName = Object.fromEntries([...group.querySelectorAll('text')].map((t) => [t.textContent, t]));
  return { group, byName };
};

describe('CountryNameLabels', () => {
  it('names the big countries at their pins at world view', () => {
    const { group, byName } = names({ zoom: 1 });
    expect(byName.Russia).toBeTruthy();
    expect(byName.Brazil).toBeTruthy();
    expect(Number(byName.Russia.getAttribute('x'))).toBe(COUNTRY_BY_CODE.RU.pinX);
    expect(group.getAttribute('aria-hidden')).toBe('true');
    expect(group.getAttribute('class')).toContain('pointer-events-none');
    expect(group.getAttribute('class')).toContain('fill-map-names');
  });

  it('leaves a micro-state’s dot unnamed until the map is zoomed in far', () => {
    expect(names({ zoom: 1 }).byName.Monaco).toBeUndefined();
    expect(names({ zoom: 4 }).byName.Monaco).toBeUndefined();
    expect(names({ zoom: 6 }).byName.Monaco).toBeTruthy();
  });

  it('names every place by the closest zoom it needs', () => {
    const { byName } = names({ zoom: 10 });
    for (const name of ['Malta', 'Grenada', 'Tuvalu', 'Singapore']) expect(byName[name]).toBeTruthy();
    // Goa is just part of India (15 Dec 2026): no name of its own
    expect(byName.Goa).toBeUndefined();
  });

  it('puts a visited country’s name under its star badge', () => {
    const plain = Number(names({ zoom: 1 }).byName.Russia.getAttribute('y'));
    const starred = Number(names({ zoom: 1, visitsByCode: { RU: 'VISITED' } }).byName.Russia.getAttribute('y'));
    expect(starred - plain).toBeCloseTo(badgeRadius(1) + 10 * 0.55);
  });

  it('names Antarctica unless it is hidden', () => {
    expect(names({ zoom: 1 }).byName.Antarctica).toBeTruthy();
    expect(names({ zoom: 1, showAntarctica: false }).byName.Antarctica).toBeUndefined();
  });

  it('names the UK’s nations instead of the UK on a map that splits it', () => {
    const whole = names({ zoom: 10 }).byName;
    expect(whole['United Kingdom']).toBeTruthy();
    expect(whole.England).toBeUndefined();
    const split = names({ zoom: 10, splitUk: true }).byName;
    expect(split['United Kingdom']).toBeUndefined();
    for (const nation of ['England', 'Scotland', 'Wales', 'Northern Ireland']) expect(split[nation]).toBeTruthy();
  });

  // 14 Dec 2026, the user's report: Madagascar and the DR Congo had no name at the world view
  it('shrinks a name a little to fit at the world view: Madagascar, Uganda, Austria', () => {
    for (const zoom of [WORLD_VIEW, LAPTOP_VIEW]) {
      const { byName } = names({ zoom });
      for (const name of ['Madagascar', 'Uganda', 'Austria', 'Zimbabwe']) {
        expect(byName[name], `${name} at zoom ${zoom}`).toBeTruthy();
        expect(sizeOf(byName[name], zoom)).toBeLessThan(usualSize(zoom));
        expect(sizeOf(byName[name], zoom)).toBeGreaterThanOrEqual(usualSize(zoom) * 0.75 - 1e-9);
      }
    }
  });

  it('lets a long name run a little past its country’s edges: the Democratic Republic of the Congo', () => {
    const name = 'Democratic Republic of the Congo';
    const text = names({ zoom: WORLD_VIEW }).byName[name];
    expect(text).toBeTruthy();
    const drawnWidth = sizeOf(text, WORLD_VIEW) * nameWidthEms(name);
    expect(drawnWidth).toBeGreaterThan(COUNTRY_LABEL_WIDTH.CD);
    expect(drawnWidth).toBeLessThanOrEqual(COUNTRY_LABEL_WIDTH.CD * 1.25);
  });

  it('never lets a name run far past its country: the Republic of the Congo waits for a closer zoom', () => {
    expect(names({ zoom: WORLD_VIEW }).byName['Republic of the Congo']).toBeUndefined();
    expect(names({ zoom: 1 }).byName['Republic of the Congo']).toBeUndefined();
    expect(names({ zoom: 4 }).byName['Republic of the Congo']).toBeTruthy();
  });

  it('draws no name below three quarters of the usual size or over a quarter wider than its country, out to zoom 2', () => {
    for (const zoom of [0.5, LAPTOP_VIEW, WORLD_VIEW, 1, 2 ** 0.5, 2]) {
      for (const text of names({ zoom }).group.querySelectorAll('text')) {
        const name = text.textContent;
        const size = sizeOf(text, zoom);
        expect(size, `${name} at zoom ${zoom}`).toBeGreaterThanOrEqual(usualSize(zoom) * 0.75 - 1e-9);
        expect(size * nameWidthEms(name), `${name} at zoom ${zoom}`).toBeLessThanOrEqual(COUNTRY_LABEL_WIDTH[CODE_BY_NAME[name]] * 1.25 + 1e-9);
      }
    }
  });

  it('sets a name too wide for its country smaller than the rest', () => {
    const { byName } = names({ zoom: 10 });
    // The group's size is the usual one; a squeezed name carries its own
    expect(byName.Malta.getAttribute('font-size')).not.toBeNull();
    expect(byName.Russia.getAttribute('font-size')).toBeNull();
  });

  // 13 Dec 2026, the user's wish: an option for "country names in their own name and character set"
  it('names each place in English, in the page’s language, unless asked for their own', () => {
    const { byName } = names({ zoom: 10 });
    expect(byName.Japan.hasAttribute('lang')).toBe(false);
    expect(byName['日本']).toBeUndefined();
  });

  it('names each place in its own language and script, tagged with it, when asked', () => {
    const { byName } = names({ zoom: 10, ownNames: true });
    expect(byName.Japan).toBeUndefined();
    expect(byName['日本'].getAttribute('lang')).toBe('ja');
    expect(byName['Россия'].getAttribute('lang')).toBe('ru');
    expect(byName['Brasil'].getAttribute('lang')).toBe('pt');
    expect(byName['مصر'].getAttribute('lang')).toBe('ar');
    // At the same pin as the English name
    expect(Number(byName['Россия'].getAttribute('x'))).toBe(COUNTRY_BY_CODE.RU.pinX);
    // A place with no own name keeps the English (Antarctica)
    expect(byName.Antarctica.hasAttribute('lang')).toBe(false);
  });

  it('shows a country with several own names by its first, main one', () => {
    const { byName } = names({ zoom: 10, ownNames: true });
    expect(byName.Schweiz.getAttribute('lang')).toBe('de');
    expect(byName.Suisse).toBeUndefined();
  });

  it('sizes an own name by its script: China’s two characters fit where its English name did', () => {
    const english = names({ zoom: 1 }).byName.China;
    const own = names({ zoom: 1, ownNames: true }).byName['中国'];
    expect(english.getAttribute('font-size')).toBeNull();
    expect(own.getAttribute('font-size')).toBeNull();
  });

  it('names the UK’s nations in theirs on a map that splits it', () => {
    const { byName } = names({ zoom: 10, splitUk: true, ownNames: true });
    expect(byName.Cymru.getAttribute('lang')).toBe('cy');
    expect(byName.Alba.getAttribute('lang')).toBe('gd');
  });
});
