// The links that open a new tab without saying so (audit 3, 23 Dec 2026, D1; WCAG 3.2.5): an
// element with target="_blank" in JSX whose name never says "new tab". Used by
// check-house-rules.mjs, which fails the build on one, and tested in
// tests/unit/scripts/newTabLinks.test.js.
//
// A link says it with <NewTabHint /> (or NEW_TAB_WORDS, or the words themselves) inside it, or at
// the end of its aria-label (`aria-label`, AppAnchor's `ariaLabel`, a button's `label`). A label
// worked out in code (`aria-label={offerLinkLabel(offer)}`) can't be read here, so it's trusted.
// `target: '_blank'` set in an object (OfferTile, MapIconButton) isn't JSX and isn't checked:
// their labels say it.

const SAYS_IT = /new tab|<NewTabHint\b|\bNEW_TAB_WORDS\b/i;
const LABEL = /\b(?:aria-label|ariaLabel|label)=(?:'([^']*)'|"([^"]*)"|\{`([^`]*)`\}|(\{[^}]*\}))/;

/**
 * Every new-tab element in a file's source (comments stripped) that doesn't say it opens a new
 * tab. -> `[{ index, tag }]`, `index` where its `target` is.
 */
export function unsaidNewTabLinks(src) {
  const found = [];
  for (const m of src.matchAll(/\btarget=(?:'_blank'|"_blank"|\{'_blank'\}|\{"_blank"\})/g)) {
    const open = src.lastIndexOf('<', m.index);
    const tag = src.slice(open + 1).match(/^[A-Za-z][\w.]*/)?.[0];
    if (!tag) continue;
    // The opening tag ends at the first `>` that isn't an arrow's
    const rest = src.slice(open).match(/^<(?:=>|[^>])*>/);
    if (!rest) continue;
    const opening = rest[0];
    const label = opening.match(LABEL);
    if (label) {
      const [, single, double, template, expression] = label;
      if (expression !== undefined) continue;
      if (SAYS_IT.test(single ?? double ?? template ?? '')) continue;
      found.push({ index: m.index, tag });
      continue;
    }
    const contentStart = open + opening.length;
    const close = opening.endsWith('/>') ? contentStart : src.indexOf(`</${tag}>`, contentStart);
    const content = close < 0 ? '' : src.slice(contentStart, close);
    if (!SAYS_IT.test(content)) found.push({ index: m.index, tag });
  }
  return found;
}
