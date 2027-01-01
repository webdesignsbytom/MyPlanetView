import { FiCode, FiImage, FiUserPlus, FiUsers } from 'react-icons/fi';
import { ROLE_LABELS, canEditRole, canManageRole, managesSharing } from './shareRoles';
import { pluralCount } from '../functions/plural.js';

// The share dialog's row left open this visit (17 Dec 2026, the user's design and wishes: Invite
// people, Manage access, Embed on your website and Slideshows each fold open under their row, and
// opening one closes the others), so the dialog opens again as it was left. None to start with;
// sessionStorage, read as the dialog first draws (it only ever draws in the browser).
export const SHARE_ROW_KEY = 'mpv:shareRowOpen';

/** The row left open this visit, or null. */
export function keptOpenRow() {
  try {
    return sessionStorage.getItem(SHARE_ROW_KEY) || null;
  } catch {
    return null;
  }
}

/** Keeps `id` as the open row for the rest of the visit (null: none open). */
export function keepOpenRow(id) {
  try {
    if (id) sessionStorage.setItem(SHARE_ROW_KEY, id);
    else sessionStorage.removeItem(SHARE_ROW_KEY);
  } catch {
    // Storage blocked: the row stays as chosen while the dialog is open
  }
}

/** The open row after pressing `id`'s: it, closing any other, or none if it was the open one. */
export const nextOpenRow = (open, id) => (open === id ? null : id);

// The rows, in order, and who sees which: a map's or a trip's managers Invite people and People
// with access, a map's managers Put it on your website, a map's editors (managers too) its
// Slideshows. ShareDialog draws them; ShareLoading lays the same ones out unseen, to be as tall.
// Since 21 Dec 2026 (the user's pick from the design lab: "easy use option 2 anywhere we have the
// share modal like that") each is a slim ticket with a line saying what's in it (`rowSummary`);
// "Manage access" became "People with access", "Embed on your website" "Put it on your website".
// Its managers are its owner, co-owners and, since 2 Jan 2027, editors (managesSharing; on a trip,
// `manages`, what the trip's reply says).
export const SHARE_ROW_TITLES = {
  invite: 'Invite people',
  access: 'People with access',
  embed: 'Put it on your website',
  slideshows: 'Slideshows',
};
export const SHARE_ROW_ICONS = { invite: FiUserPlus, access: FiUsers, embed: FiCode, slideshows: FiImage };

export function shareRowsFor(resource, role, said = null) {
  const isMap = resource === 'maps';
  const manages = managesSharing(resource, role, said);
  return [manages && 'invite', manages && 'access', manages && isMap && 'embed', isMap && canEditRole(role) && 'slideshows'].filter(Boolean);
}

/** The people a map or trip is shared with (its owner left out): "No one yet", "1 person", "4 people". */
export function peopleWords(count) {
  const n = Number(count) || 0;
  if (n <= 0) return 'No one yet';
  return pluralCount(n, 'person', 'people');
}

/**
 * The line under a row's name, saying what's in it: Invite people's roles, how many people have
 * access and your part in it, whether the website's code can be used yet (`linkOn`), how many
 * slideshows (`shows`, null while unknown).
 */
export function rowSummary(row, { resource = 'maps', role = 'OWNER', people = 0, linkOn = false, shows = null } = {}) {
  // An editor offers viewers and editors only (2 Jan 2027)
  if (row === 'invite') return resource === 'trips' || !canManageRole(role) ? 'By email, as a viewer or editor' : 'By email, as a viewer, editor or co-owner';
  if (row === 'access') return `${peopleWords(people)} · you’re the ${(ROLE_LABELS[role] || 'Viewer').toLowerCase()}`;
  if (row === 'embed') return linkOn ? 'Your map on a blog or website, kept up to date' : 'Needs “Anyone with the link” above';
  if (row === 'slideshows') return Number.isInteger(shows) ? `${shows} saved, each with its own link` : 'Each with its own link';
  return '';
}
