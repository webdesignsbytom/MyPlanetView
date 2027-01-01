// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  declarations,
  fullSheetOf,
  markupClasses,
  siteSheetLinks,
  siteSheetProblems,
  styledClasses,
} from '../../../scripts/lib/siteSheetChecks.mjs';

// What a finished build's check of its two stylesheets looks at (scripts/check-site-sheets.mjs;
// 31 Dec 2026, the audit's SPD-3)

const PUBLIC_HREF = '/assets/s-p.css';
const FULL_HREF = '/assets/s-f.css';
const page = (classes, sheet = `<link rel="stylesheet" crossorigin="" href="${PUBLIC_HREF}" data-site-sheet="public">`) =>
  `<!doctype html><html data-full-sheet="${FULL_HREF}" data-prerendered="page"><head><style>.from-the-inlined-css{}</style></head><body><div class="${classes}"></div>${sheet}<script>const s = 'class="md:grid-cols-3"';</script></body></html>`;
const SHELL = `<html data-full-sheet="${FULL_HREF}"><head><link rel="stylesheet" crossorigin href="${FULL_HREF}" data-site-sheet="full"></head></html>`;
const PUBLIC_CSS = '@layer utilities{.flex{display:flex}.p-2{padding:.5rem}}';
const FULL_CSS = '@layer utilities{.flex{display:flex}.p-2,.p-x{padding:.5rem}@media (min-width:48rem){.md\\:grid-cols-3{grid-template-columns:repeat(3,minmax(0,1fr))}}}';
const check = (overrides = {}) =>
  siteSheetProblems({ pages: [{ file: 'about.html', html: page('flex p-2 a-marker') }], appShell: SHELL, publicCss: PUBLIC_CSS, fullCss: FULL_CSS, publicHref: PUBLIC_HREF, fullHref: FULL_HREF, ...overrides });

describe('reading a page', () => {
  it('finds the sheets it links, the full one it names, and the classes of its markup alone', () => {
    expect(siteSheetLinks(page('flex'))).toEqual({ public: [PUBLIC_HREF], full: [] });
    expect(siteSheetLinks(SHELL)).toEqual({ public: [], full: [FULL_HREF] });
    expect(fullSheetOf(page('flex'))).toBe(FULL_HREF);
    expect([...markupClasses(page('flex  p-2'))]).toEqual(['flex', 'p-2']);
  });
});

describe('reading a stylesheet', () => {
  it("finds the classes its selectors name, Tailwind's escapes undone", () => {
    expect([...styledClasses('.md\\:grid-cols-3{}.w-\\[72\\%\\]:hover{}.\\31 0{}.a .b,.c::after{}')]).toEqual(['md:grid-cols-3', 'w-[72%]', '10', 'a', 'b', 'c']);
  });

  it('lists each declaration with where it sits, one per selector', () => {
    expect([...declarations('@media (x){.a,.b{color:red}}')]).toEqual(['@media (x) | .a | color:red', '@media (x) | .b | color:red']);
    expect(declarations('@media (x){.a,.b{color:red}}').has([...declarations('@media (x){.a{color:red}}')][0])).toBe(true);
  });
});

describe('siteSheetProblems', () => {
  it('passes a build whose sheets and pages are as they should be', () => {
    expect(check()).toEqual([]);
  });

  it('finds a public rule the full sheet lacks', () => {
    expect(check({ publicCss: `${PUBLIC_CSS}.only-public{color:red}` })[0]).toMatch(/the full one lacks/);
  });

  it('finds a pre-rendered page that links the full sheet, or not the public one', () => {
    const both = page('flex', `<link rel="stylesheet" href="${PUBLIC_HREF}" data-site-sheet="public"><link rel="stylesheet" href="${FULL_HREF}" data-site-sheet="full">`);
    expect(check({ pages: [{ file: 'faq.html', html: both }] })).toEqual(['faq.html links the full sheet: a public page draws with the public one alone']);
    expect(check({ pages: [{ file: 'faq.html', html: page('flex', '') }] })).toEqual(['faq.html must link the public sheet once']);
  });

  it('finds a class a pre-rendered page uses that only the full sheet has', () => {
    expect(check({ pages: [{ file: 'faq.html', html: page('flex md:grid-cols-3 p-x') }] })).toEqual(['faq.html uses classes only the full sheet has: md:grid-cols-3, p-x']);
  });

  it('finds an app shell that links the public sheet, and skips the shell without a pre-render', () => {
    expect(check({ appShell: page('flex') })).toEqual(['app-shell.html must link the full sheet once and not the public one']);
    expect(check({ appShell: null })).toEqual([]);
  });
});
