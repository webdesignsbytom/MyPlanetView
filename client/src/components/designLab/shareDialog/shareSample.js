import { useState } from 'react';
// Utils
import { LINK_ACCESS_OPTIONS } from '@/utils/sharing/shareRoles';

// The map every share dialog sample shows (the design lab, 21 Dec 2026, the user's wish: "copy it
// onto the design lab page and then do a couple of new designs below it"): a solo map with its
// owner's places lit, a few pins, two editors and viewers, an invite waiting and two slideshows.
// Made up, and nothing here is saved or sent: every sample keeps its own copy for the visit.

export const SAMPLE_NAME = 'Maya’s world';

// Places visited or lived in, lit gold in the picture
const PLACES = [
  'US', 'CA', 'MX', 'CU', 'PE', 'CL', 'AR', 'BR', 'IS', 'NO', 'SE', 'GB', 'IE', 'FR', 'ES', 'PT', 'IT', 'DE', 'NL', 'CH', 'AT',
  'HR', 'GR', 'TR', 'MA', 'EG', 'JO', 'AE', 'KE', 'TZ', 'ZA', 'NA', 'IN', 'NP', 'LK', 'TH', 'VN', 'KH', 'MY', 'SG', 'ID', 'JP',
  'KR', 'AU', 'NZ',
];
// Pinned moments, one a bucket list tick (gold)
const PINS = [
  { id: 'pin-paris', latitude: 48.8584, longitude: 2.2945 },
  { id: 'pin-kyoto', latitude: 35.0116, longitude: 135.7681 },
  { id: 'pin-peru', latitude: -13.1631, longitude: -72.545 },
  { id: 'pin-cape', latitude: -33.9249, longitude: 18.4241, bucketItemId: 'bucket-table-mountain' },
];
export const SAMPLE_PICTURE = Object.freeze({ codes: PLACES, pins: PINS });
export const SAMPLE_PLACE_COUNT = PLACES.length;

// The map's one traveller, Maya, linked to her account: so no room for a co-owner
export const SAMPLE_TRAVELLERS = Object.freeze([{ id: 'traveller-maya', name: 'Maya', userId: 'user-maya' }]);

const PEOPLE = [
  { userId: 'user-priya', name: 'Priya Shah', email: 'priya.shah@example.com', role: 'EDITOR' },
  { userId: 'user-tom', name: 'Tom Walsh', email: 'tom.walsh@example.com', role: 'VIEWER' },
  { userId: 'user-chloe', name: 'Chloe Martin', email: 'chloe.martin@example.com', role: 'VIEWER' },
];
const INVITES = [{ id: 'invite-sue', email: 'sue.clarke@example.com', role: 'VIEWER', expiresAt: '2027-01-04T12:00:00.000Z' }];

export const SAMPLE_SHOWS = Object.freeze([
  { id: 'show-japan', title: 'Japan in spring', photoCount: 48, createdAt: '2026-11-30T10:00:00.000Z', code: 'SHW2-JPN8-SPR4' },
  { id: 'show-best', title: 'The best of 2025', photoCount: 120, createdAt: '2026-01-02T10:00:00.000Z', code: 'BST2-5YRS-9PHT' },
]);
// First Class keeps 100 slideshows a map
export const SAMPLE_SHOWS_LIMIT = 100;

// "Reset link" moves on through these, as a new code would
const CODES = ['2DNH-8CFW-SB7K', 'QX7M-4PRT-9WHA', 'H3KD-Z8NB-62TF'];

const DAY_MS = 24 * 60 * 60 * 1000;

/** Two letters for a person's disc: their initials, else the start of their address. */
export function initials(person) {
  const words = String(person.name || '').trim().split(/\s+/).filter(Boolean);
  if (words.length >= 2) return `${words[0][0]}${words[words.length - 1][0]}`.toUpperCase();
  if (words.length === 1) return words[0].slice(0, 2).toUpperCase();
  return String(person.email || '?').slice(0, 2).toUpperCase();
}

/** The access choice's words: `{ value, label, hint }`. */
export const accessOf = (value) => LINK_ACCESS_OPTIONS.find((o) => o.value === value) || LINK_ACCESS_OPTIONS[0];

/**
 * One sample's sharing, kept in its own state: who can open it, the people and invites, the link's
 * code. Each change shows at once; nothing goes to the server. `sharing` is shaped as the server's
 * reply, for the dialog's own parts.
 */
export function useSampleSharing() {
  const [linkAccess, setLinkAccess] = useState('ANYONE_WITH_LINK');
  const [members, setMembers] = useState(PEOPLE);
  const [invites, setInvites] = useState(INVITES);
  const [shows, setShows] = useState(SAMPLE_SHOWS);
  const [codeAt, setCodeAt] = useState(0);
  const shareCode = CODES[codeAt % CODES.length];
  const link = `${typeof window === 'undefined' ? '' : window.location.origin}/shared/${shareCode}`;
  return {
    linkAccess,
    setLinkAccess,
    linkOn: linkAccess === 'ANYONE_WITH_LINK',
    members,
    invites,
    shows,
    shareCode,
    link,
    peopleCount: members.length + invites.length,
    sharing: { linkAccess, members, invites, shareCode, owner: { name: 'Maya Lindqvist', email: 'maya@example.com' } },
    setRole: (userId, role) => setMembers((all) => all.map((m) => (m.userId === userId ? { ...m, role } : m))),
    remove: (userId) => setMembers((all) => all.filter((m) => m.userId !== userId)),
    cancelInvite: (id) => setInvites((all) => all.filter((i) => i.id !== id)),
    // As the dialog's add: a promise, the address kept as typed (lower case)
    invite: async ({ email, role }) => {
      setInvites((all) => [...all, { id: `invite-${email}-${all.length}`, email, role, expiresAt: new Date(Date.now() + 14 * DAY_MS).toISOString() }]);
    },
    removeShow: (id) => setShows((all) => all.filter((s) => s.id !== id)),
    resetLink: () => setCodeAt((n) => n + 1),
  };
}
