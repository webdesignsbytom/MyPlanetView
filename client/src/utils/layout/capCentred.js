// A one-line title centred in its header by its letters (21 Dec 2026, the user's rule: "single
// lines of text in headers get centered vertically"). Gelasio's line box keeps room under the
// capitals for letters' tails, so a title centred by its box sits high beside a close stamp. Its
// box is trimmed to the capitals' top and the baseline (text-box, as the site bar's words); where
// the browser doesn't know text-box, nudged down instead. For a title alone on its row, never one
// with a line of words under it.
export const CAP_CENTRED =
  '[text-box:trim-both_cap_alphabetic] not-supports-[text-box:trim-both_cap_alphabetic]:translate-y-[0.045em]';
