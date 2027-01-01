// Small sums on numbers. The server's copy is server/src/utils/numbers.js, compared by a test.

/** A number kept between two others: (12, 0, 10) -> 10. If the two cross, the upper one wins. */
export const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
