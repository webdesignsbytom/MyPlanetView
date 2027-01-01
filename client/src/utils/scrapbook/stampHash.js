// A postage stamp's picks (its shade, its texture, a country page's scene) come from its place's
// code or its scene's name through this, so each is the same on every visit and every render
// (nothing random in a render: the pre-rendered pages must match), and close codes land far apart.

/** An FNV-1a hash of `text`. */
export function stampHash(text) {
  let hash = 2166136261;
  for (const char of String(text || '')) hash = Math.imul(hash ^ char.charCodeAt(0), 16777619) >>> 0;
  return hash;
}
