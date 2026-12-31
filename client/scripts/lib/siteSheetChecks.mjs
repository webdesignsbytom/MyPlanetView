// What scripts/check-site-sheets.mjs checks in a finished build (the two stylesheets of
// scripts/lib/siteSheets.mjs; 31 Dec 2026, the audit's SPD-3).
import postcss from 'postcss';

const LINK = /<link\b[^>]*>/g;
const CLASS_ATTRIBUTE = /\sclass="([^"]*)"/g;
const SCRIPTS_AND_STYLES = /<(script|style)\b[^>]*>[\s\S]*?<\/\1>/g;
const CLASS_IN_SELECTOR = /\.((?:\\[0-9a-fA-F]{1,6}\s?|\\[^\n0-9a-fA-F]|[\w-]|[^\x00-\x7F])+)/g;
const ESCAPE = /\\(?:([0-9a-fA-F]{1,6})\s?|([^\n]))/g;

const attribute = (tag, name) => new RegExp(`\\s${name}="([^"]*)"`).exec(tag)?.[1] ?? null;

/** The stylesheets a page links, by the data-site-sheet they carry: { public: [href], full: [href] } */
export function siteSheetLinks(html) {
  const links = { public: [], full: [] };
  for (const [tag] of html.matchAll(LINK)) {
    const sheet = attribute(tag, 'data-site-sheet');
    if (sheet in links) links[sheet].push(attribute(tag, 'href'));
  }
  return links;
}

/** The full sheet's address, from <html data-full-sheet> */
export const fullSheetOf = (html) => /<html\b[^>]*\sdata-full-sheet="([^"]+)"/.exec(html)?.[1] ?? null;

/** Every class a page's markup uses (not its scripts' or styles' text) */
export function markupClasses(html) {
  const classes = new Set();
  for (const [, value] of html.replace(SCRIPTS_AND_STYLES, '').matchAll(CLASS_ATTRIBUTE)) {
    for (const name of value.split(/\s+/)) if (name) classes.add(name);
  }
  return classes;
}

const unescape = (name) => name.replace(ESCAPE, (_, hex, char) => (hex ? String.fromCodePoint(parseInt(hex, 16)) : char));

/** Every class a stylesheet's selectors name */
export function styledClasses(css) {
  const classes = new Set();
  postcss.parse(css).walkRules((rule) => {
    for (const [, name] of rule.selector.matchAll(CLASS_IN_SELECTOR)) classes.add(unescape(name));
  });
  return classes;
}

// Where a declaration sits: its at-rules, then one selector of its rule
const contextOf = (node) => {
  const chain = [];
  for (let at = node; at && at.type !== 'root'; at = at.parent) if (at.type === 'atrule') chain.unshift(`@${at.name} ${at.params}`);
  return chain.join(' » ');
};

/**
 * Every declaration of a stylesheet with where it sits, one per selector (a minifier joins rules
 * with the same declarations, `.a,.b{...}`, and only one sheet may have both)
 */
export function declarations(css) {
  const found = new Set();
  postcss.parse(css).walkDecls((decl) => {
    const value = `${decl.prop}:${decl.value}${decl.important ? '!important' : ''}`;
    const selectors = decl.parent.type === 'rule' ? decl.parent.selectors : [''];
    for (const selector of selectors) found.add(`${contextOf(decl.parent)} | ${selector.trim()} | ${value}`);
  });
  return found;
}

const some = (list, most = 12) => (list.length > most ? `${list.slice(0, most).join(', ')} and ${list.length - most} more` : list.join(', '));

/**
 * The problems in a build: `pages` the pre-rendered pages ({ file, html }), `appShell` the app shell's
 * HTML (null without a pre-render), `publicCss` and `fullCss` the two sheets' text
 */
export function siteSheetProblems({ pages, appShell, publicCss, fullCss, publicHref, fullHref }) {
  const problems = [];
  const fullRules = declarations(fullCss);
  const notInFull = [...declarations(publicCss)].filter((rule) => !fullRules.has(rule));
  if (notInFull.length) problems.push(`the public sheet has ${notInFull.length} rule(s) the full one lacks, so adding the full one could reorder them: ${some(notInFull, 5)}`);

  if (appShell !== null) {
    const links = siteSheetLinks(appShell);
    if (links.public.length || links.full.length !== 1 || links.full[0] !== fullHref) problems.push('app-shell.html must link the full sheet once and not the public one');
  }

  const publicClasses = styledClasses(publicCss);
  const onlyInFull = new Set([...styledClasses(fullCss)].filter((name) => !publicClasses.has(name)));
  for (const { file, html } of pages) {
    const links = siteSheetLinks(html);
    if (links.full.length) problems.push(`${file} links the full sheet: a public page draws with the public one alone`);
    if (links.public.length !== 1 || links.public[0] !== publicHref) problems.push(`${file} must link the public sheet once`);
    const missing = [...markupClasses(html)].filter((name) => onlyInFull.has(name)).sort();
    if (missing.length) problems.push(`${file} uses classes only the full sheet has: ${some(missing)}`);
  }
  return problems;
}
