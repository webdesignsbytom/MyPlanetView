// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 3 Dec 2026, the user's wish: every page but the map on the user's dark leather
// (src/assets/site/dark-leather.png) over the atlas navy, in place of the drawn paper grain.
// Since 17 Dec 2026 (the user's wish: the bucket list page for light mode, its navy copy for
// dark) that's dark mode's ground, and light mode's is the cream paper
const STYLES = path.resolve(process.cwd(), 'src/styles');
const css = fs.readFileSync(path.join(STYLES, 'index.css'), 'utf8');

function utility(name) {
  const start = css.indexOf(`@utility ${name} {`);
  expect(start, name).toBeGreaterThan(-1);
  return css.slice(start, css.indexOf('\n}', start));
}

describe('the atlas pages’ leather', () => {
  it('is the navy with the leather tile over it, and the tile is in the assets', () => {
    const leather = utility('atlas-leather');
    expect(leather).toContain('background-color: var(--atlas-night)');
    const url = leather.match(/background-image: url\('([^']+)'\)/)?.[1];
    expect(url).toBe('../assets/site/dark-leather.png');
    const file = path.resolve(STYLES, url);
    expect(fs.existsSync(file)).toBe(true);
    // a PNG, partly see-through (RGBA, or a palette with a tRNS chunk), so the navy under it
    // is the token's
    const bytes = fs.readFileSync(file);
    expect(bytes.subarray(1, 4).toString()).toBe('PNG');
    const colourType = bytes[25];
    expect(colourType === 6 || (colourType === 3 && bytes.includes(Buffer.from('tRNS')))).toBe(true);
  });

  it('is every atlas page’s ground in dark mode, the cream paper in light, nothing blended over it', () => {
    const page = utility('atlas-page');
    const dark = page.indexOf('@media (prefers-color-scheme: dark)');
    expect(dark).toBeGreaterThan(-1);
    // Light mode first: the paper, no leather (19 Dec 2026, the user's wish: a paler ground,
    // #faf5ee, its own token, so dark mode's cream cards keep --atlas-paper)
    expect(page.slice(0, dark)).toContain('background-color: var(--atlas-ground)');
    expect(css).toMatch(/--atlas-ground: #faf5ee;/);
    expect(page.slice(0, dark)).not.toContain('@apply atlas-leather');
    expect(page.slice(dark)).toContain('@apply atlas-leather');
    expect(page).not.toContain('background-blend-mode');
    expect(page).not.toContain('feTurbulence');
  });
});
