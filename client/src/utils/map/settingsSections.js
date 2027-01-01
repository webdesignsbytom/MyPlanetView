// Settings' parts (18 Dec 2026, the user's design: a list down the side, each part a page of its
// own in two columns): how the map looks first, then, for the map's editors, the map itself,
// "This map" split up so each part is short (the user: "break it down into more, like adding a
// import tab ... lets do what is best and simple for the user"). `edit`: the map's editors (the
// owner, co-owners and editors); `owner`: its owner. The places been to's look and the map's design
// were the owner's and co-owners' until 2 Jan 2027 (the user: "editors and owners should have
// pretty much the same powers").
import { getStoredItem, setStoredItem } from '../functions/safeStorage.js';

export const SETTINGS_SECTIONS = Object.freeze([
  { id: 'style', label: 'Map style', group: 'look' },
  { id: 'visited', label: 'Visited places', group: 'look', edit: true },
  { id: 'design', label: 'Custom design', group: 'look', edit: true },
  { id: 'overlays', label: 'Map overlays', group: 'look' },
  { id: 'details', label: 'Map details', group: 'look' },
  { id: 'preferences', label: 'Preferences', group: 'look' },
  { id: 'thisMap', label: 'This map', group: 'map', edit: true },
  { id: 'plan', label: 'Plan', group: 'map', owner: true },
  { id: 'import', label: 'Import and download', group: 'map', edit: true },
]);

// The part last shown, kept for the visit, so Settings opens where it was left
export const SETTINGS_SECTION_KEY = 'mpv:settingsSection';

/**
 * The parts this person sees: everyone how the map looks; the map's editors also the places been
 * to's look and the map's design (`visited`, `design`: whether this map page can change them), its
 * details, import and download; its owner its plan. `canManage` is no longer asked: nothing here is
 * the owner's and co-owners' alone (2 Jan 2027).
 */
export function settingsSectionsFor({ hasMap = false, canEdit = false, isOwner = false, visited = false, design = false } = {}) {
  return SETTINGS_SECTIONS.filter((section) => {
    if (section.id === 'visited') return hasMap && canEdit && visited;
    if (section.id === 'design') return hasMap && canEdit && design;
    if (section.owner) return hasMap && canEdit && isOwner;
    if (section.edit) return hasMap && canEdit;
    return true;
  });
}

/** The part to show: the one kept for the visit while this person has it, else the first. */
export function openingSection(sections, kept = keptSettingsSection()) {
  return sections.some((section) => section.id === kept) ? kept : sections[0].id;
}

export function keptSettingsSection() {
  return getStoredItem(SETTINGS_SECTION_KEY, 'sessionStorage');
}

export function keepSettingsSection(id) {
  setStoredItem(SETTINGS_SECTION_KEY, id, 'sessionStorage');
}
