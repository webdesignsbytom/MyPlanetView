// The Strings panel's words for each kind of string (25 Nov 2026, the user's wish: the visited
// and the planned strings apart; 19 Dec 2026, the user's design: what they are and how they work
// behind a "?" button, StringsPanel; the rest in its controls, StringsTab).
export const STRING_WORDS = Object.freeze({
  VISITED: {
    choice: 'Visited',
    list: 'Visited strings',
    none: 'No strings yet',
    intro: 'Tie string between the places you’ve been, like pins and thread on a corkboard map. Each place you mark visited joins the one you went to before it.',
    how: 'On the map, click two countries to tie a string between them; click a string to take it off. Automatically follows each trip’s route, then joins the other places in the order you first went.',
    from: 'your trips and first visits',
    nothingNew: 'Nothing new to add: your trips and first visits are already strung.',
    removeAll: 'Remove all visited strings',
    removeAsk: 'Remove every visited string?',
    removed: 'Every visited string is off.',
    plural: 'strings',
  },
  PLANNED: {
    choice: 'Planned',
    list: 'Planned strings',
    none: 'No planned strings yet',
    intro: 'Tie string between the places you plan to go, in a colour of its own. Each place you mark “Want to go” joins the one you marked before it.',
    how: 'On the map, click two countries to tie a planned string between them; click one to take it off. Automatically follows each planned trip’s route, then joins your “want to go” places in the order you marked them.',
    from: 'your planned trips and the places you want to go',
    nothingNew: 'Nothing new to add: your plans are already strung.',
    removeAll: 'Remove all planned strings',
    removeAsk: 'Remove every planned string?',
    removed: 'Every planned string is off.',
    plural: 'planned strings',
  },
});

// What the colours' "?" says
export const STRING_COLOUR_HELP =
  'These colours are part of this map’s design, so everyone who opens the map sees them. Each map style keeps its own.';

// Each kind's list folded away for the rest of the visit (sessionStorage; 19 Dec 2026, the user's
// wish: "visited strings needs to be collapsable with open and close arrows"; PanelFoldSection)
export const STRINGS_LIST_CLOSED_KEYS = Object.freeze({ VISITED: 'mpv:visitedStringsClosed', PLANNED: 'mpv:plannedStringsClosed' });

/** The dropdown's choice for a kind: "Planned · 3". */
export const stringChoiceLabel = (kind, count) => `${STRING_WORDS[kind].choice} · ${count}`;
