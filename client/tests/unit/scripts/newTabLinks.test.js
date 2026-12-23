// @vitest-environment node
// Links that open a new tab say so to screen readers (audit 3, 23 Dec 2026, D1): the house-rules
// check's rule (scripts/newTabLinks.mjs), on made-up sources and on the site's own.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { unsaidNewTabLinks } from '../../../scripts/newTabLinks.mjs';

const tags = (src) => unsaidNewTabLinks(src).map((found) => found.tag);

describe('a link that opens a new tab', () => {
  it('is found when nothing in it or its label says so', () => {
    expect(tags(`<a href={x} target='_blank' rel='noopener'>{photo.author}</a>`)).toEqual(['a']);
    expect(tags(`<AppAnchor href={x} target="_blank">Read more</AppAnchor>`)).toEqual(['AppAnchor']);
    expect(tags(`<Link to={PRICING} target={'_blank'} onClick={() => go()}>See the plans</Link>`)).toEqual(['Link']);
    expect(tags(`<a href={x} target='_blank' aria-label='Open the map'><Icon /></a>`)).toEqual(['a']);
    expect(tags(`<a href={x} target='_blank' aria-label={\`Open \${name}\`} />`)).toEqual(['a']);
  });

  it('passes with the hint, the words or the constant inside it', () => {
    expect(tags(`<a href={x} target='_blank'>\n  {photo.author}\n  <NewTabHint />\n</a>`)).toEqual([]);
    expect(tags(`<a href={x} target='_blank'>Map<span className='sr-only'> (opens in a new tab)</span></a>`)).toEqual([]);
    expect(tags(`<a href={x} target='_blank'>{name}{NEW_TAB_WORDS}</a>`)).toEqual([]);
  });

  it('passes with the words at the end of its label, and trusts a label worked out in code', () => {
    expect(tags(`<a href={x} target='_blank' aria-label='Open the screenshot (opens in a new tab)'><img alt='' /></a>`)).toEqual([]);
    expect(tags(`<AppAnchor href={x} target='_blank' ariaLabel={\`Open \${name} in a new tab\`}>x</AppAnchor>`)).toEqual([]);
    expect(tags(`<a href={x} target='_blank' aria-label={offerLinkLabel(offer)}>x</a>`)).toEqual([]);
  });

  it('leaves links that open where they are alone', () => {
    expect(tags(`<a href={x}>Here</a><Link to='/map'>Map</Link><a href={x} target='_self'>Same tab</a>`)).toEqual([]);
  });

  it('checks each link on its own', () => {
    const src = `<p><a href={a} target='_blank'>A<NewTabHint /></a> and <a href={b} target='_blank'>B</a></p>`;
    const found = unsaidNewTabLinks(src);
    expect(found).toHaveLength(1);
    expect(src.slice(found[0].index)).toMatch(/^target='_blank'>B</);
  });
});

describe('the site’s own links', () => {
  it('all say when they open a new tab (the labs aside)', () => {
    const SRC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../src');
    const LABS = /^(pages\/dev|components\/(designLab|homeDraft|heroLab|buttonColourLab)|dev)\//;
    const unsaid = [];
    const walk = (dir) => {
      for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        const rel = path.relative(SRC, full).split(path.sep).join('/');
        if (entry.isDirectory()) walk(full);
        else if (/\.(js|jsx)$/.test(entry.name) && !LABS.test(rel)) {
          const src = fs.readFileSync(full, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
          for (const { tag } of unsaidNewTabLinks(src)) unsaid.push(`${rel} <${tag}>`);
        }
      }
    };
    walk(SRC);
    expect(unsaid).toEqual([]);
  });
});
