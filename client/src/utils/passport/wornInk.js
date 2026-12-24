// A worn stamp's wear (components/common/WornInk.jsx): which of a few, the same every time

export const WORN_SEEDS = [3, 11, 19, 27, 35, 43, 51];

// A number from a stamp's key (its place, its id…), the same every time (FNV-1a; its own, so the
// map's loading screen, in the site's first code, needs nothing more)
export function wornHash(key) {
  let hash = 2166136261;
  for (const char of String(key)) hash = Math.imul(hash ^ char.codePointAt(0), 16777619);
  return hash >>> 0;
}

// A stamp's own wear, the same every time, by its key
export const wornSeed = (key) => WORN_SEEDS[wornHash(key) % WORN_SEEDS.length];
