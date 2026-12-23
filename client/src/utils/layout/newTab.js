// What a link that opens a new tab says to screen readers, after its own words (audit 3, 23 Dec
// 2026, D1; WCAG 3.2.5): components/common/NewTabHint.jsx inside a link, or the end of an
// aria-label. scripts/check-house-rules.mjs fails a new-tab link that doesn't say it.
export const NEW_TAB_WORDS = ' (opens in a new tab)';
