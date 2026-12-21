// The share dialog drawn a few ways in the design lab (21 Dec 2026, the user's wish: "i think we
// need a bit of a redesign for the share modal, its just not great. can you copy it onto the design
// lab page and then do a couple of new designs below it"): new ones, each by
// components/designLab/shareDialog/ with a made-up map (shareSample.js). The user chose the
// boarding pass the same day ("easy use option 2 anywhere we have the share modal like that"), so
// the dialog as it was (a copy drawn by its own parts) went, and the boarding pass is marked (now).
export const SHARE_DIALOG_DESIGNS = Object.freeze([
  {
    id: 'pass',
    name: 'A boarding pass (now)',
    about:
      'The name said once. The top is a ticket: who can open it and what that means, then your role, the people and the places as a boarding pass’s facts, the map on its stub. The link with “Share” in words, then the four parts as slim tickets with a line each saying what’s in them.',
  },
  {
    id: 'hero',
    name: 'The map across the top',
    about:
      'The map’s picture the dialog’s whole width, the name under it. Who can open it is two big buttons, the chosen one burgundy, said plainly (“Only people I add”). The four parts are buttons two to a row; the one pressed opens under them.',
  },
  {
    id: 'tabs',
    name: 'Send it from here',
    about:
      'One step fewer: the “Send” tab has the message, the link and the apps and email right away, no second dialog. People, the website code and slideshows each have a tab of their own, the site’s tabs with the chosen one burgundy.',
  },
]);
