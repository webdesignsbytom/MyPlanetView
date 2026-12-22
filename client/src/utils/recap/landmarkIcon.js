// Which icon a landmark stamped gets on the year in travel's list (22 Dec 2026, the user's wish:
// "these stamps are too small. just use a variety of icons instead"): a landmark has no kind of
// its own, so its name says it (a cathedral, a bridge, a national park…), the first rule that
// fits; anything else takes one of the general ones by its place in the list, so they vary.
const RULES = [
  ['mosque', /\b(mosque|masjid)\b/],
  ['temple', /\b(temple|wat|pagoda|stupa|angkor)\b/],
  ['shrine', /\b(shrine|torii|jinja)\b/],
  ['church', /\b(cathedral|church|basilica|abbey|chapel|minster|duomo|sagrada|notre)\b/],
  ['synagogue', /\bsynagogue\b/],
  ['castle', /\b(castle|palace|fort|fortress|citadel|kremlin|alhambra|château|chateau|schloss)\b/],
  ['bridge', /\b(bridge|aqueduct|gate|arch|arc)\b/],
  ['water', /\b(falls|waterfall|lake|bay|beach|reef|lagoon|fjord|sea|river|springs)\b/],
  ['mountain', /\b(national park|mount|mountain|canyon|valley|volcano|glacier|peak|rock|cliffs?|desert)\b/],
  ['tree', /\b(forest|garden|gardens|park|jungle|woods)\b/],
  ['tower', /\b(tower|needle|obelisk|statue|monument|memorial|column)\b/],
  ['hall', /\b(museum|opera|parthenon|acropolis|capitol|parliament|library|university|theatre|theater|forum)\b/],
];
const GENERAL = ['landmark', 'monument', 'hall', 'bridge'];

export function landmarkIcon(name, index = 0) {
  const words = String(name || '').toLowerCase();
  for (const [icon, pattern] of RULES) if (pattern.test(words)) return icon;
  return GENERAL[Math.abs(index) % GENERAL.length];
}
