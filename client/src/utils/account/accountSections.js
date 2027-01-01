// The account page's sections and their groups (19 Dec 2026, the user's wish: "a full redesign to
// match the cool styles we have been doing elsewhere. but we dont want to go over the top cos its
// more of a data page then a show off page"): its cards in this order, and its index down the
// side (a "Go to" dropdown on a phone), each section under its group. Each card's id is
// `account-<id>`, its heading `account-<id>-heading` (other pages link to
// /account#account-plan-heading, so they never change). Each card's header names its group over its
// title and says in a line (`blurb`) what it's for (20 Dec 2026, the user's wish: the headers on the
// lighter paper, as a country's ticket is headed). Pure.

export const ACCOUNT_GROUPS = Object.freeze([
  // Its cards' eyebrow reads "Your" (21 Dec 2026, the user's wish); the index's group stays "You"
  { id: 'you', label: 'You', kicker: 'Your' },
  { id: 'membership', label: 'Membership' },
  { id: 'travels', label: 'Your travels' },
  { id: 'privacy', label: 'Privacy' },
]);

export const ACCOUNT_SECTIONS = Object.freeze([
  { id: 'profile', title: 'Profile', group: 'you', blurb: 'Your name and photo, as the people you share maps with see them.' },
  { id: 'email', title: 'Email', group: 'you', blurb: 'The address you sign in with, and where our emails go.' },
  { id: 'password', title: 'Password', group: 'you', blurb: 'Change the password you sign in with.' },
  { id: 'two-step', title: 'Two-step sign-in', group: 'you', blurb: 'A code from an app on your phone each time you sign in.' },
  { id: 'sessions', title: 'Devices', group: 'you', blurb: 'Sign out of your other browsers and devices, or this one.' },
  { id: 'plan', title: 'Your plan', group: 'membership', blurb: 'Your travel class, your maps and how you pay.' },
  { id: 'gifts', title: 'Gifts', group: 'membership', blurb: 'Open a gift you were given, or give a year of travel.' },
  { id: 'invite', title: 'Invite a friend', group: 'membership', blurb: 'Give a friend a free month, and earn one yourself.' },
  { id: 'postcards', title: 'Postcards you sent', group: 'travels', blurb: 'Every postcard you’ve sent, each by a link of its own.' },
  { id: 'import', title: 'Bring your travels', group: 'travels', blurb: 'Map your travels from your photos, or bring them from Polarsteps.' },
  { id: 'emails', title: 'Emails we send', group: 'privacy', blurb: 'Choose which of our emails you get.' },
  { id: 'data', title: 'Your data', group: 'privacy', blurb: 'A copy of everything your account holds.' },
  { id: 'delete', title: 'Delete account', group: 'privacy', danger: true, blurb: 'Close your account for good, and choose what happens to your maps.' },
]);

/** A section's card's id and its heading's. */
export const sectionId = (id) => `account-${id}`;
export const sectionHeadingId = (id) => `account-${id}-heading`;

/** A section's group's name, as the index heads it ("Membership"). */
export const groupLabel = (groupId) => ACCOUNT_GROUPS.find((group) => group.id === groupId)?.label ?? '';

/** A section's card's kicker: its group's own `kicker` ("Your"), else the group's name. */
export const groupKicker = (groupId) => {
  const group = ACCOUNT_GROUPS.find((item) => item.id === groupId);
  return group?.kicker ?? group?.label ?? '';
};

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
