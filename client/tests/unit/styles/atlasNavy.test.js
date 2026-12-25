// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 3 Dec 2026, the user's wish: every page but the map on the atlas navy. Since 17 Dec 2026 (the
// user's wish: the bucket list page for light mode, its navy copy for dark) that's dark mode's
// ground, and light mode's is the cream paper. Plain navy, no picture over it (26 Dec 2026, the
// user's word)
const STYLES = path.resolve(process.cwd(), 'src/styles');
const css = fs.readFileSync(path.join(STYLES, 'index.css'), 'utf8');

function utility(name) {
  const start = css.indexOf(`@utility ${name} {`);
  expect(start, name).toBeGreaterThan(-1);
  return css.slice(start, css.indexOf('\n}', start));
}

describe('the atlas pages’ navy', () => {
  it('is the plain navy, with no picture over it, as are the home page’s top and the site bar', () => {
    const navy = utility('atlas-navy');
    expect(navy).toContain('background-color: var(--atlas-night)');
    expect(navy).not.toContain('url(');
    expect(utility('atlas-band')).not.toContain('url(');
    const bar = fs.readFileSync(path.join(STYLES, 'siteBar.css'), 'utf8');
    const rule = bar.slice(bar.indexOf('[data-site-bar] {'), bar.indexOf('mask-image', bar.indexOf('[data-site-bar] {')));
    expect(rule).toContain('linear-gradient');
    expect(rule).not.toContain('url(');
  });

  it('is every atlas page’s ground in dark mode, the cream paper in light, nothing blended over it', () => {
    const page = utility('atlas-page');
    const dark = page.indexOf('@media (prefers-color-scheme: dark)');
    expect(dark).toBeGreaterThan(-1);
    // Light mode first: the paper (19 Dec 2026, the user's wish: a paler ground,
    // #faf5ee, its own token, so dark mode's cream cards keep --atlas-paper)
    expect(page.slice(0, dark)).toContain('background-color: var(--atlas-ground)');
    expect(css).toMatch(/--atlas-ground: #faf5ee;/);
    expect(page.slice(0, dark)).not.toContain('@apply atlas-navy');
    expect(page.slice(dark)).toContain('@apply atlas-navy');
    expect(page).not.toContain('background-blend-mode');
    expect(page).not.toContain('feTurbulence');
  });
});
