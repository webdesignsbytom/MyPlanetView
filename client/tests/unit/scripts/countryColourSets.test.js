// @vitest-environment node
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { COUNTRY_COLOUR_SETS, countryColourSetIn } from '../../../scripts/countryColourSets.mjs';
import { wearSetInBrand, wearSetInCss, wearSetInStyle } from '../../../scripts/swap-country-colours.mjs';
import { SHARE_CARD_COLOURS } from '@/utils/constants/brandColours';
import { COUNTRIES } from '@/utils/map/countries';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { COUNTRY_COLOUR } from '@/utils/map/countryStyle';
import { regionParent } from '@/utils/map/regionPlaces';
import { pastelNumberFor } from '@/utils/map/visitStatus';

// The World map's country colour sets (23 Dec 2026): the site wears one whole set, and
// scripts/swap-country-colours.mjs swaps between them and back without touching anything else.

const read = (rel) => readFileSync(new URL(`../../../${rel}`, import.meta.url), 'utf8');
const FILES = { css: 'src/styles/index.css', style: 'src/utils/map/countryStyle.js', brand: 'src/utils/constants/brandColours.js' };
const WEAR = { css: wearSetInCss, style: wearSetInStyle, brand: wearSetInBrand };
const NAMES = Object.keys(COUNTRY_COLOUR_SETS);
const HEX = /^#[0-9a-f]{6}$/;
// Each token's first (light-mode) value in index.css
const firstToken = (css, token) => new RegExp(`--${token}:\\s*([^;]+);`).exec(css)?.[1].trim();
// COUNTRY_COLOUR as a countryStyle.js text has it
const groupsIn = (js) => Object.fromEntries([.../^export const COUNTRY_COLOUR = \{(.*)\};$/m.exec(js)[1].matchAll(/([A-Z]{2}): (\d)/g)].map(([, c, n]) => [c, Number(n)]));
const changedLines = (a, b) => a.split('\n').filter((line, i) => line !== b.split('\n')[i]).length;

describe('the World map’s country colour sets', () => {
  it('each has seven colours, a border and a colour number for the same countries', () => {
    const codes = Object.keys(COUNTRY_COLOUR_SETS.classic.groups).sort();
    for (const name of NAMES) {
      const set = COUNTRY_COLOUR_SETS[name];
      expect(set.visits, name).toHaveLength(7);
      for (const hex of [...set.visits, set.edge]) expect(hex, name).toMatch(HEX);
      expect(Object.keys(set.groups).sort(), name).toEqual(codes);
      for (const [code, n] of Object.entries(set.groups)) {
        expect(COUNTRY_COLOUR[code], code).toBeDefined();
        expect(n >= 1 && n <= 7, `${name} ${code}`).toBe(true);
      }
    }
  });

  it('the site wears one whole set: its countries, colours, borders, and the share card’s copy', () => {
    const name = countryColourSetIn(COUNTRY_COLOUR);
    expect(NAMES).toContain(name);
    const set = COUNTRY_COLOUR_SETS[name];
    const css = read(FILES.css);
    expect([1, 2, 3, 4, 5, 6, 7].map((n) => firstToken(css, `map-visit-${n}`))).toEqual([...set.visits]);
    expect(firstToken(css, 'map-land-edge')).toBe(set.edge);
    expect(SHARE_CARD_COLOURS.visits).toEqual([...set.visits]);
    expect(SHARE_CARD_COLOURS.landEdge).toBe(set.edge);
  });

  it('swapping to another set changes only its lines, and swapping back leaves every file as it was', () => {
    const worn = countryColourSetIn(COUNTRY_COLOUR);
    for (const other of NAMES.filter((n) => n !== worn)) {
      const swapped = {};
      for (const [key, rel] of Object.entries(FILES)) {
        const text = read(rel);
        swapped[key] = WEAR[key](text, COUNTRY_COLOUR_SETS[other]);
        expect(WEAR[key](swapped[key], COUNTRY_COLOUR_SETS[worn]), rel).toBe(text);
      }
      expect(countryColourSetIn(groupsIn(swapped.style))).toBe(other);
      // Only the set's countries move; the label widths below stay
      const before = groupsIn(read(FILES.style));
      const after = groupsIn(swapped.style);
      expect(Object.keys(after).filter((c) => after[c] !== before[c]).every((c) => c in COUNTRY_COLOUR_SETS[other].groups)).toBe(true);
      expect(changedLines(read(FILES.style), swapped.style)).toBe(1);
      // index.css: the seven colours and the border; brandColours.js: the share card's two lines
      expect(changedLines(read(FILES.css), swapped.css)).toBeLessThanOrEqual(8);
      expect(changedLines(read(FILES.brand), swapped.brand)).toBeLessThanOrEqual(2);
      expect(firstToken(swapped.css, 'map-land-edge')).toBe(COUNTRY_COLOUR_SETS[other].edge);
    }
  });

  // Touching, as scripts/generate-country-style.mjs works it out: points of two shapes within
  // about one cell of each other, and a micro-state (a dot) touches any shape close to its pin
  const CELL = 0.8;
  const MICRO_REACH = 8;
  const pointsOf = (d) => {
    const t = d.match(/[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?/g) || [];
    const pts = [];
    let x = 0, y = 0, sx = 0, sy = 0, cmd = null, i = 0;
    const n = () => parseFloat(t[i++]);
    while (i < t.length) {
      if (/[a-zA-Z]/.test(t[i])) cmd = t[i++];
      if (cmd === 'M' || cmd === 'm') { x = cmd === 'M' ? n() : x + n(); y = cmd === 'M' ? n() : y + n(); sx = x; sy = y; cmd = cmd === 'M' ? 'L' : 'l'; }
      else if (cmd === 'L') { x = n(); y = n(); }
      else if (cmd === 'l') { x += n(); y += n(); }
      else if (cmd === 'H') x = n();
      else if (cmd === 'h') x += n();
      else if (cmd === 'V') y = n();
      else if (cmd === 'v') y += n();
      else if (cmd === 'Z' || cmd === 'z') { x = sx; y = sy; continue; }
      else throw new Error(`Unsupported path command ${cmd}`);
      pts.push([x, y]);
    }
    return pts;
  };

  it('in every set, the countries it moves never share a colour with a country they touch', () => {
    const coloured = COUNTRIES.filter((c) => c.kind !== 'SPECIAL');
    const cells = new Map();
    const pointsByCode = {};
    for (const { code } of coloured) {
      pointsByCode[code] = (COUNTRY_SHAPES[code] ?? []).flatMap(pointsOf);
      for (const [px, py] of pointsByCode[code]) {
        const key = `${Math.floor(px / CELL)},${Math.floor(py / CELL)}`;
        if (!cells.has(key)) cells.set(key, new Set());
        cells.get(key).add(code);
      }
    }
    const touching = (code) => {
      const found = new Set();
      const country = coloured.find((c) => c.code === code);
      if (!pointsByCode[code].length) {
        for (const [other, pts] of Object.entries(pointsByCode)) if (pts.some(([px, py]) => Math.hypot(px - country.pinX, py - country.pinY) < MICRO_REACH)) found.add(other);
      }
      for (const [px, py] of pointsByCode[code]) {
        const cx = Math.floor(px / CELL), cy = Math.floor(py / CELL);
        for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (const other of cells.get(`${cx + dx},${cy + dy}`) ?? []) found.add(other);
      }
      found.delete(code);
      return [...found];
    };
    for (const name of NAMES) {
      const set = COUNTRY_COLOUR_SETS[name];
      const colourOf = (code) => set.groups[regionParent(code) ?? code] ?? pastelNumberFor(code);
      for (const code of Object.keys(set.groups)) {
        const near = touching(code).filter((other) => (regionParent(other) ?? other) !== code);
        expect(near.length, code).toBeGreaterThan(0);
        for (const other of near) expect(colourOf(other), `${name}: ${code} and ${other}`).not.toBe(colourOf(code));
      }
    }
  });
});
