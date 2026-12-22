// The share card's design chosen for each kind of card, and the map style with it (22 Dec 2026, the
// user's wish: "save their preference… so next time for each share option it loads the previous
// style first in the options list"). Kept on the device (localStorage) as { [kind]: { design,
// mapStyle } }: the map card's, the trip card's, the year's… each its own. ShareCardPreview offers
// the designs (ticketCards.js `cardDesigns`) with the one kept first.

export const CARD_DESIGN_KEY = 'mpv:shareCardDesigns';

const text = (value) => (typeof value === 'string' && value ? value : null);

function keptAll() {
  try {
    const kept = JSON.parse(window.localStorage.getItem(CARD_DESIGN_KEY) || '{}');
    return kept && typeof kept === 'object' && !Array.isArray(kept) ? kept : {};
  } catch {
    return {};
  }
}

/** The design and map style kept for this kind of card: `{ design, mapStyle }`, each an id or null. */
export function keptCardDesign(kind) {
  const kept = keptAll()[kind];
  return { design: text(kept?.design), mapStyle: text(kept?.mapStyle) };
}

/** Keep this kind of card's design and map style (null: the design's own map). */
export function keepCardDesign(kind, { design, mapStyle = null }) {
  if (!kind) return;
  try {
    window.localStorage.setItem(CARD_DESIGN_KEY, JSON.stringify({ ...keptAll(), [kind]: { design: text(design), mapStyle: text(mapStyle) } }));
  } catch {
    // Storage off: it's chosen for this picture only
  }
}

/** The designs in the order offered: the one kept first, then the rest in their own order. */
export function designsKeptFirst(designs, keptId) {
  const kept = designs.find((design) => design.id === keptId);
  return kept ? [kept, ...designs.filter((design) => design !== kept)] : designs;
}
