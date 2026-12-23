// The house rules, enforced at build time (ported from NextDummy's houseRules test).
//
// Colour comes from the tokens in src/styles/index.css: no hex, no rgb()/hsl(),
// no white/black or Tailwind palette classes in components. A colour literal in a
// component ignores light/dark mode and the map styles, so it fails the build.
//
// Layout is grid and gap (no flex, no vertical margins). New code follows it; the
// template code that predates the rule is only counted, as a warning.
//
// Form fields are the components/ui ones: a bare <input>, <textarea> or <select> elsewhere
// fails the build (21 Dec 2026), as it draws a field of its own.
//
// Progress bars are components/common/ProgressBar: the browser's own <progress> fails the build
// (22 Dec 2026), as the browser draws it in its own colour.
//
// Run: node scripts/check-house-rules.mjs   (also runs in `prebuild`)

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { unsaidNewTabLinks } from './newTabLinks.mjs';

const SRC = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'src');

// Allowed a literal colour: values for things that render without CSS
// (the theme-color meta tag, the web manifest).
const COLOUR_EXEMPT = new Set([
  'utils/constants/brandColours.js',
  // Dev-only dropdown tuner: <input type="color"> only takes hex.
  'pages/dev/SelectLabPage.jsx',
  // The home page's globe is drawn on a canvas, which can't read the tokens.
  'utils/home/globeColours.js',
  // The design lab's share-card looks (dev server only): drawn on a canvas too, the user's
  // test area (audit 2, 22 Dec 2026).
  'utils/designLab/shareCardDesigns.js',
  // The share cards' designs, drawn on a canvas (22 Dec 2026, moved from the design lab).
  'utils/shareCard/ticketCards.js',
  // The picture lab's ticket designs of the site's other pictures, on a canvas (24 Dec 2026).
  'utils/designLab/pictureTicketDesigns.js',
]);

function sourceFiles(dir = SRC, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) sourceFiles(full, out);
    else if (/\.(js|jsx)$/.test(entry.name)) out.push(full);
  }
  return out;
}

const FILES = sourceFiles().map((f) => ({
  rel: path.relative(SRC, f).split(path.sep).join('/'),
  // Comments stripped, so a comment naming a banned pattern doesn't trip it. A block comment
  // keeps its line breaks, so the lines reported are the file's own.
  src: fs
    .readFileSync(f, 'utf8')
    .replace(/\/\*[\s\S]*?\*\//g, (comment) => comment.replace(/[^\n]/g, ''))
    .replace(/^\s*\/\/.*$/gm, ''),
}));

function hits(pattern, exempt = new Set()) {
  const found = [];
  for (const { rel, src } of FILES) {
    if (exempt.has(rel)) continue;
    src.split('\n').forEach((line, i) => {
      const m = line.match(pattern);
      if (m) found.push(`${rel}:${i + 1}  ${m[0].trim()}`);
    });
  }
  return found;
}

const UTILITY =
  '(?:bg|text|border|ring|fill|stroke|from|to|via|decoration|outline|divide|placeholder|caret|accent|shadow)';
const PALETTE =
  'slate|gray|grey|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose';

const COLOUR_RULES = [
  ['hex literal', /(?<![\w&])#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?(?:[0-9a-fA-F]{2})?\b/],
  ['rgb()/hsl() literal', /\b(?:rgba?|hsla?)\s*\(/],
  ['white/black class', new RegExp(`\\b${UTILITY}-(?:white|black)(?:/\\d{1,3})?\\b`)],
  ['Tailwind palette class', new RegExp(`\\b${UTILITY}-(?:${PALETTE})-\\d{2,3}(?:/\\d{1,3})?\\b`)],
  ['colour in an arbitrary value', /\[[^\]]*(?:#[0-9a-fA-F]{3,8}|rgba?\(|hsla?\()[^\]]*\]/],
];

const LAYOUT_RULES = [
  ['flex', /\b(?:inline-)?flex(?:-(?:row|col|wrap|nowrap|1|auto|initial|none))?\b/],
  ['vertical margin', /(?<!scroll-)\b(?:mt|mb|my)-(?:\d|px|auto)/],
];

let failed = 0;
for (const [label, pattern] of COLOUR_RULES) {
  const found = hits(pattern, COLOUR_EXEMPT);
  if (found.length) {
    failed += found.length;
    console.error(`\n✖ ${label} (${found.length}): use a colour token from src/styles/index.css`);
    for (const f of found) console.error(`   ${f}`);
  }
}

// Form fields are components/ui's (21 Dec 2026, the user's wish: one look for every form, the
// contact form's): a bare <input>, <textarea> or <select> elsewhere, or ui/'s surface class
// borrowed for one, draws a field of its own. The exceptions are fields with nothing of their
// own to draw: a hidden file picker, a colour swatch, a radio card's hidden radio.
const FIELD_EXEMPT_DIRS = ['components/ui/', 'pages/dev/', 'components/designLab/'];
const BARE_INPUT_TYPES = new Set(['file', 'color', 'radio']);
const fieldProblems = [];
for (const { rel, src } of FILES) {
  if (FIELD_EXEMPT_DIRS.some((dir) => rel.startsWith(dir))) continue;
  const lineOf = (index) => src.slice(0, index).split('\n').length;
  for (const m of src.matchAll(/<(input|textarea|select)\b((?:=>|[^>])*)>/g)) {
    if (m[1] === 'input') {
      const type = m[2].match(/\btype=(?:'([\w-]+)'|"([\w-]+)"|\{'([\w-]+)'\})/);
      if (type && BARE_INPUT_TYPES.has(type[1] || type[2] || type[3])) continue;
    }
    fieldProblems.push(`${rel}:${lineOf(m.index)}  <${m[1]}${m[1] === 'input' ? ` ${(m[2].match(/\btype=\S+/) || ['(no type)'])[0]}` : ''}>`);
  }
  for (const m of src.matchAll(/\bINPUT_SURFACE_CLASS\b/g)) fieldProblems.push(`${rel}:${lineOf(m.index)}  INPUT_SURFACE_CLASS`);
}
if (fieldProblems.length) {
  console.error(`\n✖ hand-made form field (${fieldProblems.length}): use the components/ui inputs (TextInput, TextAreaInput, CheckboxInput, RangeInput, the *OptionSelects…)`);
  for (const f of fieldProblems) console.error(`   ${f}`);
  console.error('\nHouse rules: every form field is a components/ui one, so they all look alike.');
  process.exit(1);
}

// Progress bars are the site's (22 Dec 2026, the user's wish: "uniform style and design across the
// site"): the browser's own <progress> draws in its own colour (green on Windows), whatever the
// site asks, so every bar is components/common/ProgressBar.
const barProblems = [];
for (const { rel, src } of FILES) {
  const lineOf = (index) => src.slice(0, index).split('\n').length;
  for (const m of src.matchAll(/<progress\b/g)) barProblems.push(`${rel}:${lineOf(m.index)}  <progress>`);
}
if (barProblems.length) {
  console.error(`\n✖ the browser's own progress bar (${barProblems.length}): use components/common/ProgressBar`);
  for (const f of barProblems) console.error(`   ${f}`);
  console.error('\nHouse rules: every progress bar is the site\'s own, so they all look alike.');
  process.exit(1);
}

// A link that opens a new tab says so to screen readers (audit 3, 23 Dec 2026, D1; WCAG 3.2.5):
// <NewTabHint /> inside it, or NEW_TAB_WORDS at the end of its aria-label (scripts/newTabLinks.mjs).
// The labs (dev server only) are left out.
const NEW_TAB_EXEMPT_DIRS = ['pages/dev/', 'components/designLab/', 'components/heroLab/', 'components/buttonColourLab/', 'dev/'];
const tabProblems = [];
for (const { rel, src } of FILES) {
  if (NEW_TAB_EXEMPT_DIRS.some((dir) => rel.startsWith(dir))) continue;
  for (const { index, tag } of unsaidNewTabLinks(src)) tabProblems.push(`${rel}:${src.slice(0, index).split('\n').length}  <${tag} target="_blank">`);
}
if (tabProblems.length) {
  console.error(`\n✖ a link that opens a new tab without saying so (${tabProblems.length}): put <NewTabHint /> (components/common) inside it, or end its aria-label with NEW_TAB_WORDS`);
  for (const f of tabProblems) console.error(`   ${f}`);
  console.error('\nHouse rules: a screen reader is told before a link takes it to a new tab.');
  process.exit(1);
}

let layoutCount = 0;
for (const [, pattern] of LAYOUT_RULES) layoutCount += hits(pattern).length;

if (failed) {
  console.error(`\nHouse rules: ${failed} colour problem(s). Colour comes from tokens only.`);
  process.exit(1);
}
console.log(`✔ House rules: no literal colours in ${FILES.length} files.`);
if (layoutCount) {
  console.warn(`⚠ Layout: ${layoutCount} flex / vertical-margin uses (grid and gap preferred; template code predates the rule).`);
}
