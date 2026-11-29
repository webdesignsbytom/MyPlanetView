/**
 * JSON-LD, made safe to drop inside `<script type="application/ld+json">`.
 *
 * ── WHY JSON.stringify IS NOT ENOUGH ──
 *
 * The browser decides where a script element ends before anything parses the
 * JSON inside it, and it ends at the first `</script` it meets, even in the
 * middle of a JSON string. `JSON.stringify` leaves `<` alone, so any value that
 * contains `</script>` closes the tag early and whatever follows it is read as
 * HTML.
 *
 * That was a live hole on one site until 28 November 2026. Its discussion page
 * and public profile put a member's display name into their JSON-LD, Better
 * Auth accepts any string as a name, and so a member could set their name to
 * `</script><img src=x onerror=...>`, reply to a thread, and run script for
 * every visitor who opened it. Every site and template now writes JSON-LD
 * through this same helper. See item 13 of SECURITY-BASELINE.md (in docs/ or
 * documents/).
 *
 * ── WHY IT MATTERS HERE EVEN THOUGH REACT ESCAPES TEXT ──
 *
 * When React itself renders a page to HTML on a server, it protects a text
 * child of <script> by itself. This site does not render that way: it renders in
 * the browser, and scripts/prerender.mjs saves each page with
 * `document.documentElement.outerHTML`. A browser writes a script's text out
 * raw, so a `</script>` in the data closes the tag in the saved HTML and the rest
 * runs when that page is served. Tested 28 November 2026. The helper output has
 * no `<` or `>` in it at all, so the saved page is safe however it was rendered.
 *
 * Writing `<`, `>` and `&` as JSON unicode escapes (backslash, u, then the four
 * hex digits 003c, 003e, 0026) keeps the JSON identical once parsed: these are
 * ordinary JSON string escapes, so search engines read exactly the same data.
 * The line and paragraph separators (code points 2028 and 2029) are escaped too:
 * valid inside a JSON string, but they end a line in older JavaScript parsers.
 *
 * Use this for every JSON-LD block, as `<script type="application/ld+json">
 * {serializeJsonLd(data)}</script>` or through `__html`, whether or not the data
 * looks user-written today. ESLint fails on a bare `JSON.stringify` in either
 * place (eslint.config.js, `no-restricted-syntax`).
 *
 * No imports on purpose: client components (the FAQ, the breadcrumbs) use it too.
 *
 * The two separators are built from their code points rather than typed as
 * escapes, because a raw separator inside a regex literal is a syntax error and
 * an editor or tool that "helpfully" decodes the escape produces exactly that.
 */

const LINE_SEPARATOR = String.fromCharCode(0x2028);
const PARAGRAPH_SEPARATOR = String.fromCharCode(0x2029);

const UNSAFE = new RegExp(`[<>&${LINE_SEPARATOR}${PARAGRAPH_SEPARATOR}]`, 'g');

/** Each unsafe character, as the six-character JSON escape that stands for it. */
const ESCAPED = Object.fromEntries(
  ['<', '>', '&', LINE_SEPARATOR, PARAGRAPH_SEPARATOR].map((ch) => [
    ch,
    `\\u${ch.charCodeAt(0).toString(16).padStart(4, '0')}`,
  ])
);

/** @param {unknown} data  a JSON-LD object (or array of them) */
export function serializeJsonLd(data) {
  return JSON.stringify(data).replace(UNSAFE, (ch) => ESCAPED[ch]);
}
