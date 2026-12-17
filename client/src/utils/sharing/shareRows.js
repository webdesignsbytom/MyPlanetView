import { FiCode, FiImage, FiKey, FiUsers } from 'react-icons/fi';
import { LINK_ACCESS_OPTIONS, ROLE_LABELS, canEditRole, canManageRole } from './shareRoles';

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

// The rows, in order, and who sees which: a map's or a trip's managers Invite people and Manage
// access, a map's managers Embed on your website, a map's editors (managers too) its Slideshows.
// ShareDialog draws them; ShareLoading lays the same ones out unseen, to be as tall.
export const SHARE_ROW_TITLES = {
  invite: 'Invite people',
  access: 'Manage access',
  embed: 'Embed on your website',
  slideshows: 'Slideshows',
};
export const SHARE_ROW_ICONS = { invite: FiUsers, access: FiKey, embed: FiCode, slideshows: FiImage };

export function shareRowsFor(resource, role) {
  const isMap = resource === 'maps';
  const manages = canManageRole(role);
  return [manages && 'invite', manages && 'access', manages && isMap && 'embed', isMap && canEditRole(role) && 'slideshows'].filter(Boolean);
}

/** Manage access's summary: "Owner · Restricted". */
export function accessSummary(role, linkAccess) {
  const access = LINK_ACCESS_OPTIONS.find((o) => o.value === linkAccess) || LINK_ACCESS_OPTIONS[0];
  return `${ROLE_LABELS[role] || 'Viewer'} · ${access.label}`;
}
