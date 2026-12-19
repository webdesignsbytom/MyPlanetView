// The account page's sections and their groups (19 Dec 2026, the user's wish: "a full redesign to
// match the cool styles we have been doing elsewhere. but we dont want to go over the top cos its
// more of a data page then a show off page"): its cards in this order, and its index down the
// side (a "Go to" dropdown on a phone), each section under its group. Each card's id is
// `account-<id>`, its heading `account-<id>-heading` (other pages link to
// /account#account-plan-heading, so they never change). Pure.

export const ACCOUNT_GROUPS = Object.freeze([
  { id: 'you', label: 'You' },
  { id: 'membership', label: 'Membership' },
  { id: 'travels', label: 'Your travels' },
  { id: 'privacy', label: 'Privacy' },
]);

export const ACCOUNT_SECTIONS = Object.freeze([
  { id: 'profile', title: 'Profile', group: 'you' },
  { id: 'email', title: 'Email', group: 'you' },
  { id: 'password', title: 'Password', group: 'you' },
  { id: 'sessions', title: 'Devices', group: 'you' },
  { id: 'plan', title: 'Your plan', group: 'membership' },
  { id: 'gifts', title: 'Gifts', group: 'membership' },
  { id: 'invite', title: 'Invite a friend', group: 'membership' },
  { id: 'postcards', title: 'Postcards you sent', group: 'travels' },
  { id: 'import', title: 'Bring your travels', group: 'travels' },
  { id: 'emails', title: 'Emails we send', group: 'privacy' },
  { id: 'data', title: 'Your data', group: 'privacy' },
  { id: 'delete', title: 'Delete account', group: 'privacy', danger: true },
]);

/** A section's card's id and its heading's. */
export const sectionId = (id) => `account-${id}`;
export const sectionHeadingId = (id) => `account-${id}-heading`;

/** The groups with their sections, in order, for the index. */
export const accountGroups = () =>
  ACCOUNT_GROUPS.map((group) => ({ ...group, sections: ACCOUNT_SECTIONS.filter((section) => section.group === group.id) }));

/**
 * The section being read, by where each card's top is (`tops`, in the sections' order, each its
 * distance from the window's top in pixels): the last one whose top has reached `line` (a third
 * of the way down the window), else the first; and the last one once the page is scrolled to its
 * end (`atEnd`), as the last cards can be too short to reach the line.
 */
export function currentSection(tops, line, atEnd = false) {
  if (!tops.length) return null;
  if (atEnd) return ACCOUNT_SECTIONS[tops.length - 1].id;
  let at = 0;
  tops.forEach((top, index) => {
    if (top <= line) at = index;
  });
  return ACCOUNT_SECTIONS[at].id;
}
