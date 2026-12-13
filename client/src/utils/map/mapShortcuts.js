// The map's keyboard shortcuts (13 Dec 2026, the user's idea: Ctrl+H to hide the menus, Ctrl+G
// for the gallery, Ctrl + a country's code; made single keys, as Google Maps, YouTube and Gmail
// have them, at the user's word: browsers never let a page have Ctrl+T, Ctrl+N or Ctrl+W, so
// Ctrl+TH would have opened a tab and Ctrl+WS closed the site, Ctrl+H is the browser's history,
// and on a Mac Cmd+H hides the browser). A key counts only on its own (no Ctrl, Alt or Cmd), while
// nobody is typing in a box and no dialog is open; the viewer's map setting `keyboardShortcuts`
// turns them all off (WCAG 2.1.4, Character Key Shortcuts). One list, read by the map
// (useMapShortcuts, MapExperience), the toolbar's tooltips, and the table on the map and the FAQ
// page (ShortcutsTable), so they can't drift apart. Pure: no React, as the FAQ page is eager.

/**
 * The keys, in the table's order. `key`: the event's key, lower case for a letter; `tool`: the
 * toolbar's tool it opens (and shuts), whose stamp's tooltip names the key.
 */
export const MAP_SHORTCUTS = Object.freeze([
  { id: 'menus', key: 'h', label: 'Hide or show the menus' },
  { id: 'photos', key: 'g', tool: 'photos', label: 'Photo album (the gallery)' },
  { id: 'goTo', key: '/', label: 'Go to a country: type its name or two-letter code (FR), then Enter' },
  { id: 'countries', key: 'l', tool: 'countries', label: 'Country list' },
  { id: 'stats', key: 's', tool: 'stats', label: 'Travel statistics' },
  { id: 'timeline', key: 't', tool: 'timeline', label: 'Timeline' },
  { id: 'badges', key: 'b', tool: 'badges', label: 'Badges and goals' },
  { id: 'next', key: 'w', tool: 'next', label: 'Where to go next' },
  { id: 'oneShots', key: 'o', tool: 'oneShots', label: 'Life’s One Shots' },
  { id: 'passport', key: 'p', label: 'Passport' },
  { id: 'switcher', key: 'm', tool: 'switcher', label: 'Your maps (when signed in)' },
  { id: 'fullscreen', key: 'f', label: 'Full screen, and back' },
  { id: 'help', key: '?', label: 'This list of shortcuts' },
]);

/** The map's own keys (useMapViewport), for the table: they move the map. */
export const MAP_MOVE_KEYS = Object.freeze([
  { id: 'move', keys: ['↑', '↓', '←', '→'], label: 'Move the map' },
  { id: 'zoom', keys: ['+', '−'], label: 'Zoom in and out' },
  { id: 'world', keys: ['0'], label: 'The whole world again' },
  { id: 'close', keys: ['Esc'], label: 'Close what’s open' },
]);

/** What the table and a tooltip show for a key: a letter as a capital. */
export const keyLabel = (key) => (/^[a-z]$/.test(key) ? key.toUpperCase() : key);

/** The table's rows, [{ id, keys, label }]: the shortcuts, then the keys that move the map. */
export const SHORTCUT_ROWS = Object.freeze([
  ...MAP_SHORTCUTS.map(({ id, key, label }) => ({ id, keys: [keyLabel(key)], label })),
  ...MAP_MOVE_KEYS,
]);

const BY_KEY = new Map(MAP_SHORTCUTS.map((shortcut) => [shortcut.key, shortcut]));
const BY_TOOL = new Map(MAP_SHORTCUTS.filter((shortcut) => shortcut.tool).map((shortcut) => [shortcut.tool, shortcut]));

/** The keys useMapViewport moves the map with. */
export const MOVE_KEYS = new Set(['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '+', '=', '-', '_', '0']);

/** The key of a shortcut, as shown ('H' for the menus), or null. */
export function shortcutKey(id) {
  const shortcut = MAP_SHORTCUTS.find((one) => one.id === id);
  return shortcut ? keyLabel(shortcut.key) : null;
}

/** The key a toolbar tool opens with ('G' for the photo album), or null. */
export function toolShortcut(toolId) {
  const shortcut = BY_TOOL.get(toolId);
  return shortcut ? keyLabel(shortcut.key) : null;
}

/** A toolbar stamp's tooltip: "Photo album (G)", or its name alone. */
export const withShortcut = (label, key) => (key ? `${label} (${key})` : label);

/**
 * The shortcut a key press is, or null: never with Ctrl, Alt or Cmd held (the browser's and the
 * computer's own), nor while an accent or another script is being typed. Shift is allowed: ? is
 * Shift and / on most keyboards, and a capital letter (Caps Lock) is the same key.
 */
export function shortcutFor(event) {
  if (!event || event.ctrlKey || event.metaKey || event.altKey || event.isComposing) return null;
  const key = typeof event.key === 'string' && event.key.length === 1 ? event.key.toLowerCase() : null;
  return (key && BY_KEY.get(key)?.id) || null;
}

/** Whether a key press moves the map (the arrows, + − and 0), on its own. */
export const movesMap = (event) =>
  Boolean(event) && !event.ctrlKey && !event.metaKey && !event.altKey && MOVE_KEYS.has(event.key);

// Where letters are typed or keys already mean something: boxes, dropdowns, lists, sliders
const TYPING =
  'input, textarea, select, [contenteditable]:not([contenteditable="false"]), [role="textbox"], [role="combobox"], [role="searchbox"], [role="listbox"], [role="slider"], [role="spinbutton"], [role="menu"]';

/** Whether a key pressed there is being typed (a box, a dropdown...): no shortcut then. */
export function isTypingTarget(target) {
  if (!target || typeof target.closest !== 'function') return false;
  if (target.isContentEditable) return true;
  return Boolean(target.closest(TYPING));
}

/** Whether a dialog that keeps the keys to itself is open (a modal one, the phone's menu). */
export const modalOpen = (doc = typeof document === 'undefined' ? null : document) =>
  Boolean(doc?.querySelector('[aria-modal="true"], dialog[open]'));

/**
 * Whether focus is nowhere in particular (the page, the map page's main area): the arrows then
 * move the map, as they do once it's focused.
 */
export function focusIsLoose(target, doc = typeof document === 'undefined' ? null : document) {
  if (!target || !doc) return false;
  return target === doc.body || target === doc.documentElement || target.id === 'main-content';
}
