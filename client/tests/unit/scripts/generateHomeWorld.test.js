// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// The home page's faint world (scripts/generate-home-world.mjs; 24 Dec 2026, the user's pick from
// the hero lab): two small pictures of the land, made from the map's country shapes
const CLIENT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const picture = (name) => fs.readFileSync(path.join(CLIENT, 'src/assets/home', name), 'utf8');

describe('the home page’s faint world', () => {
  it('is up to date with the map’s country shapes', () => {
    expect(() => execFileSync(process.execPath, ['scripts/generate-home-world.mjs', '--check'], { cwd: CLIENT, stdio: 'pipe' })).not.toThrow();
  });

  it('is the map’s box, the land filled in one and edged in the other, the edges a fine line at any size', () => {
    const land = picture('world-land.svg');
    const edges = picture('world-edges.svg');
    for (const svg of [land, edges]) expect(svg).toMatch(/^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="0 10 2000 840">/);
    expect(land).not.toMatch(/fill="none"/);
    expect(edges).toMatch(/fill="none" stroke="black" stroke-width="1\.25"[^>]*vector-effect="non-scaling-stroke"/);
    // The same land in both
    expect(land.match(/ d="([^"]+)"/)[1]).toBe(edges.match(/ d="([^"]+)"/)[1]);
  });

  // 25 Dec 2026, the user's wish: "try colouring in a few countries": the page's own, in five
  // groups (six since the user's additions and changes), each a filled picture of the same thinned
  // outlines, named by its colour's number
  it('has the few coloured countries, six filled pictures, each of outlines the land has', () => {
    const land = picture('world-land.svg').match(/ d="([^"]+)"/)[1];
    // None in lavender (6): no picture for it
    expect(fs.existsSync(path.join(CLIENT, 'src/assets/home/world-visit-6.svg'))).toBe(false);
    for (const group of [1, 2, 3, 4, 5, 7]) {
      const svg = picture(`world-visit-${group}.svg`);
      expect(svg).toMatch(/^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="0 10 2000 840"><path d="M/);
      expect(svg).not.toMatch(/fill="none"/);
      expect(svg.length).toBeLessThan(4 * 1024);
      const rings = svg.match(/ d="([^"]+)"/)[1].match(/M[^M]+/g);
      expect(rings.length).toBeGreaterThan(0);
      for (const ring of rings) expect(land.includes(ring), `group ${group}`).toBe(true);
    }
    // The script names them: no country in two groups
    const script = fs.readFileSync(path.join(CLIENT, 'scripts/generate-home-world.mjs'), 'utf8');
    const groups = JSON.parse(script.match(/export const HOME_VISITED = (\[[\s\S]*?\]);/)[1].replace(/'/g, '"').replace(/,\s*\]/g, ']'));
    // Angola and Suriname too (25 Dec 2026, the user's wish: "colour in angola and suriname"), then
    // Burma and the Dominican Republic, Burma, Suriname and Angola in neither green nor teal (the
    // user: "need burma, suriname and angola not in greens. and colour in dominican republic"), then
    // the Dominican Republic in Italy's coral (the user: "make dominican republic the same colour as
    // italy"), and Ghana in yellow (the user: "add ghana in yellow"), then green (the user: "change
    // the new one to green"), and Nicaragua in the red and Costa Rica in green (the user: "colour in
    // nicuragua in red and costa rica in green")
    expect(groups).toEqual([['EG', 'AU', 'PE'], ['FR', 'IN'], ['MA', 'JP', 'SR'], ['IT', 'CL', 'MM', 'DO', 'NI'], ['TH', 'GH', 'CR'], [], ['AO']]);
    const greens = [...groups[1], ...groups[4]];
    for (const code of ['MM', 'SR', 'AO']) expect(greens).not.toContain(code);
    expect(new Set(groups.flat()).size).toBe(groups.flat().length);
  });

  // Mexico for the own-map advert alone (31 Dec 2026, the user: "have a couple more photos"), in the
  // lavender the home page leaves unused
  it('has the own-map advert’s one more country, Mexico, a picture of its own', () => {
    const land = picture('world-land.svg').match(/ d="([^"]+)"/)[1];
    const svg = picture('own-map-visit-6.svg');
    expect(svg).toMatch(/^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="0 10 2000 840"><path d="M/);
    expect(svg.length).toBeLessThan(4 * 1024);
    for (const ring of svg.match(/ d="([^"]+)"/)[1].match(/M[^M]+/g)) expect(land.includes(ring)).toBe(true);
    const script = fs.readFileSync(path.join(CLIENT, 'scripts/generate-home-world.mjs'), 'utf8');
    expect(script).toContain("export const OWN_MAP_MORE_VISITED = ['MX'];");
  });

  // The shapes are 700 KB; a background needs far less (each about 53 KB, 20 KB sent)
  it('stays small', () => {
    for (const name of ['world-land.svg', 'world-edges.svg']) expect(picture(name).length, name).toBeLessThan(70 * 1024);
  });
});
