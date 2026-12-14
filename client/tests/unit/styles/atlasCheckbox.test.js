// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 14 Dec 2026, the user's wish: "The checkboxes dont match the site style. They need a little
// rounding on the square" (the forms plugin squares them)
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

function utility(name) {
  const start = css.indexOf(`@utility ${name} {`);
  expect(start, name).toBeGreaterThan(-1);
  return css.slice(start, css.indexOf('\n}', start));
}

describe('the atlas look’s checkboxes', () => {
  it('rounds a checkbox’s square a little, outside the poster look’s islands', () => {
    const rule = utility('atlas-paperwork').match(/& input\[type='checkbox'\]:not\(\.poster-look \*\) \{([^}]*)\}/);
    expect(rule, 'the checkbox rule').not.toBeNull();
    expect(rule[1]).toContain('border-radius: 4px;');
  });

  it('leaves radios as they are', () => {
    expect(utility('atlas-paperwork')).not.toMatch(/input\[type='radio'\][^{]*\{[^}]*border-radius/);
  });
});
