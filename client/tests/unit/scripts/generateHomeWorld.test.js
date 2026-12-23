// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// The home page's faint world (scripts/generate-home-world.mjs; 24 Dec 2026, the user's pick from
// the hero lab, design 32): two small pictures of the land, made from the map's country shapes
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

  // The shapes are 700 KB; a background needs far less (each about 53 KB, 20 KB sent)
  it('stays small', () => {
    for (const name of ['world-land.svg', 'world-edges.svg']) expect(picture(name).length, name).toBeLessThan(70 * 1024);
  });
});
