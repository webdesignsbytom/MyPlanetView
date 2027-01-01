// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 2 Jan 2027, the browser test run's finding 9: the country ticket's "Been there?" list opened
// downwards, where there was little room; Antarctica's opened upwards
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/select.css'), 'utf8').replace(/\r\n/g, '\n');

describe('select.css: the country ticket’s "Been there?"', () => {
  it('opens its list on the side with the more room, where the browser draws the styled list', () => {
    const supports = css.indexOf('@supports (appearance: base-select)');
    const rule = css.indexOf('[data-status-controls] .app-select::picker(select) {');
    expect(supports).toBeGreaterThan(-1);
    expect(rule).toBeGreaterThan(supports);
    expect(css.slice(rule, css.indexOf('}', rule))).toContain('position-try-order: most-block-size;');
  });

  it('changes nothing of its look: that rule sets where it opens, nothing else', () => {
    const rule = css.indexOf('[data-status-controls] .app-select::picker(select) {');
    const body = css.slice(css.indexOf('{', rule) + 1, css.indexOf('}', rule)).trim();
    expect(body).toBe('position-try-order: most-block-size;');
  });
});
