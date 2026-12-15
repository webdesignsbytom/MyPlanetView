// Goa is just part of India (15 Dec 2026, the user's wish): it was a region (XG). A mock store
// saved before then gets what the server's migration 20261215120000_goa_part_of_india does: a
// map's Goa moves onto India (the higher status, the earlier first visit, both notes) and its
// state IN-GA, strings and goals name India instead, and a design's colour for Goa goes.

const RANK = { WANT_TO_GO: 0, VISITED: 1, LIVED: 2 };
const GOA = 'XG';
const INDIA = 'IN';
const NOTES_MAX = 1000;

const earlier = (a, b) => (!a ? b : !b ? a : a < b ? a : b);

/** Moves the store's Goa onto India, in place. Safe to run on any store, any number of times. */
export function foldGoaIntoIndia(db) {
  const goas = (db.visits || []).filter((v) => v.countryCode === GOA);
  for (const goa of goas) {
    const notes = goa.notes ? `Goa: ${goa.notes}` : null;
    const india = db.visits.find((v) => v.mapId === goa.mapId && v.countryCode === INDIA);
    if (!india) db.visits.push({ ...goa, countryCode: INDIA, notes: notes?.slice(0, NOTES_MAX) ?? null });
    else {
      if (RANK[goa.status] > RANK[india.status]) india.status = goa.status;
      india.firstVisitedOn = earlier(india.firstVisitedOn, goa.firstVisitedOn);
      if (notes) india.notes = (india.notes ? `${india.notes} ${notes}` : notes).slice(0, NOTES_MAX);
    }
    db.subdivisionVisits ||= [];
    if (!db.subdivisionVisits.some((s) => s.mapId === goa.mapId && s.code === 'IN-GA')) {
      db.subdivisionVisits.push({ mapId: goa.mapId, code: 'IN-GA', countryCode: INDIA, status: goa.status });
    }
  }
  if (goas.length) db.visits = db.visits.filter((v) => v.countryCode !== GOA);

  // Strings: India in Goa's place, in order, once; one between Goa and India goes
  if (Array.isArray(db.mapStrings)) {
    const kept = [];
    const seen = new Set();
    for (const string of db.mapStrings) {
      let { from, to } = string;
      if (from === GOA || to === GOA) {
        const other = from === GOA ? to : from;
        if (other === GOA || other === INDIA) continue;
        [from, to] = [other, INDIA].sort();
      }
      const key = `${string.mapId}|${string.kind ?? 'VISITED'}|${from}|${to}`;
      if (seen.has(key)) continue;
      seen.add(key);
      kept.push(from === string.from && to === string.to ? string : { ...string, from, to });
    }
    db.mapStrings = kept;
  }

  for (const goal of db.goals || []) {
    if (!goal.countryCodes?.includes(GOA)) continue;
    goal.countryCodes = goal.countryCodes.includes(INDIA)
      ? goal.countryCodes.filter((code) => code !== GOA)
      : goal.countryCodes.map((code) => (code === GOA ? INDIA : code));
  }

  // A design's colours (mapDesigns.js: `map.designs`, style -> { countries }; an older store's
  // one `map.design`)
  for (const map of db.maps || []) {
    for (const design of [map.design, ...Object.values(map.designs || {})]) {
      if (design?.countries && GOA in design.countries) delete design.countries[GOA];
    }
  }

  for (const card of db.postcards || []) if (card.countryCode === GOA) card.countryCode = INDIA;
  return db;
}
