// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 14 Dec 2026, the user's pick of six button ideas, "option 2", for every quiet button on the
// atlas look: raised navy, where it was a see-through pill with a gold edge ("plain blue buttons")
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

function quietRule() {
  const start = css.indexOf('@utility atlas-paperwork {');
  expect(start).toBeGreaterThan(-1);
  const block = css.slice(start, css.indexOf('\n}', start));
  const at = block.indexOf('& .btn-paper:not(.poster-look *) {');
  expect(at, 'the quiet button’s rule').toBeGreaterThan(-1);
  // To the rule's own closing brace, its nested hover rules included
  let depth = 0;
  for (let i = block.indexOf('{', at); i < block.length; i += 1) {
    if (block[i] === '{') depth += 1;
    if (block[i] === '}') depth -= 1;
    if (depth === 0) return block.slice(at, i + 1);
  }
  throw new Error('unclosed rule');
}

describe('the atlas look’s quiet button', () => {
  it('is raised navy: a lighter navy than the panel, lit along its top, a muted gold edge, cream lettering', () => {
    const rule = quietRule();
    expect(rule).toContain('border: 1px solid var(--atlas-gold-muted);');
    expect(rule).toContain('border-radius: 999px;');
    expect(rule).toContain('background-image: linear-gradient(var(--atlas-field), var(--atlas-raised));');
    expect(rule).toContain('color: var(--btn-ink, var(--atlas-cream));');
    expect(rule).toMatch(/inset 0 1px 0 color-mix\(in srgb, var\(--atlas-cream\) 22%, transparent\)/);
    expect(rule).not.toContain('background-color: transparent');
  });

  it('turns its edge and lettering gold under the pointer, never when disabled', () => {
    const hover = quietRule().match(/&:hover:not\(:disabled\) \{([^}]*)\}/);
    expect(hover, 'the hover rule').not.toBeNull();
    expect(hover[1]).toContain('border-color: var(--atlas-gold);');
    expect(hover[1]).toContain('color: var(--btn-ink, var(--atlas-gold-bright));');
  });

  it('uses only the atlas tokens, so Black and white greys it', () => {
    expect(quietRule()).not.toMatch(/#[0-9a-f]{3,8}\b|rgb\(|hsl\(/i);
  });
});
