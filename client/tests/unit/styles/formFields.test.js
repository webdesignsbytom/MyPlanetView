// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 21 Dec 2026, the user's wish: every form on the site looks like the contact form's, a lighter
// navy field with a 1px muted gold edge (dark mode's cream cards: a cream field, a darker gold
// edge). The fields were two looks: the old poster look's paper-fields, a darker fill with a 2px
// edge, was still on a dozen containers (the trip's stop and edit forms, the welcome page, the
// admin cards, the passport's page bar). Now nothing recolours the fields on part of a page, and
// each set of colours gives a field its look whether or not its card says atlas-fields.
const SRC = path.resolve(process.cwd(), 'src');
const css = fs.readFileSync(path.join(SRC, 'styles/index.css'), 'utf8');

function utility(name) {
  const start = css.indexOf(`@utility ${name} {`);
  expect(start, name).toBeGreaterThan(-1);
  return css.slice(start, css.indexOf('\n}', start));
}

function token(block, name) {
  return block.match(new RegExp(`\\n\\s*${name}:\\s*([^;]+);`))?.[1].trim();
}

function sourceFiles(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return sourceFiles(full);
    return /\.(jsx?|css)$/.test(entry.name) ? [full] : [];
  });
}

describe('one look for every form field', () => {
  it('has no paper-fields: the old poster look’s fields are gone from the stylesheet and every component', () => {
    expect(css).not.toContain('@utility paper-fields');
    const users = sourceFiles(SRC).filter((file) => /['"`\s]paper-fields['"`\s]/.test(fs.readFileSync(file, 'utf8')));
    expect(users).toEqual([]);
  });

  it('gives a field the same fill and edge in each set of colours, card or no card', () => {
    for (const set of ['atlas-tokens-navy', 'atlas-tokens-cream']) {
      const block = utility(set);
      const fill = token(block, '--set-field');
      const edge = token(block, '--set-field-edge');
      expect(fill, set).toBeTruthy();
      expect(edge, set).toBeTruthy();
      // the raw tokens the ui/ inputs, autofill and the dropdowns read, and their utilities
      expect(token(block, '--field'), set).toBe(fill);
      expect(token(block, '--color-field'), set).toBe(fill);
      expect(token(block, '--select-bg'), set).toBe(fill);
      expect(token(block, '--field-edge'), set).toBe(edge);
      expect(token(block, '--color-field-edge'), set).toBe(edge);
      expect(token(block, '--select-border'), set).toBe(edge);
    }
  });

  it('keeps the edge 1px: only :root sets the field’s edge width', () => {
    const widths = [...css.matchAll(/--field-edge-width:\s*([^;]+);/g)].map((m) => m[1].trim());
    expect(widths).toEqual(['1px']);
    // the dropdowns' edge on an atlas page is the fields' 1px too
    expect(token(utility('atlas-paperwork'), '--select-border-width')).toBe('1px');
  });

  it('colours every placeholder on an atlas page as atlas-fields does', () => {
    const paperwork = utility('atlas-paperwork');
    expect(paperwork).toMatch(/& :not\(\.poster-look \*\)::placeholder \{\s*color: var\(--set-placeholder\);/);
    expect(utility('atlas-fields')).toContain('var(--set-placeholder');
  });
});
