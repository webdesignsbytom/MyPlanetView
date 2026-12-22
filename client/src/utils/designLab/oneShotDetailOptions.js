// Dev only (the design lab, pages/dev/DesignLabPage.jsx): a ticked One Shot's dialog
// (components/oneShots/OneShotDialog.jsx, its hero and OneShotTickDetails), drawn several ways
// (22 Dec 2026, the user's wish: "can you try some redesigns for this more in the sites style").
// The first is the dialog as it is now; the one the user picks will say (now). The same day the
// user deleted Sighting log, Stamped, Sighting pass, Postcard home and Side by side; the stamped
// ticket keeps the stamp's and the pass's parts.

// The two ticks each design is drawn for (components/designLab/OneShotDetailSample.jsx): the rhino
// with photos of yours, who saw it and a note, and the lion just ticked, with none
export const ONE_SHOT_SAMPLE_KINDS = Object.freeze(['photos', 'none']);

export const ONE_SHOT_DETAIL_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it is now',
    about: 'The dialog as the map shows it, from its own parts: since 22 Dec 2026 your pick, the stamped ticket (8), its photos with no white frame.',
  },
  {
    id: 'gallery',
    name: 'Photos first',
    about: 'The photo is the dialog’s main part: the name, list and seen line at its foot, “1 / 3” in its corner, and the photos as a strip joined under it on the lighter strip, the one showing ringed in gold. Then who saw it and the note, and the three buttons with icons.',
  },
  {
    id: 'ticket',
    name: 'Stamped ticket (your mix, now on the site)',
    about: 'Your pick of the others: the dialog as it is now (1), with a gold “Seen” stamp pressed over the photo’s foot in place of the seen line, the photo bar (2) joined under the photo, and the rest as the sign-in pages’ pass: the day and place as its route, who saw it and the note, a perforation punched at both ends, and a stub with “Life’s One Shots”, a barcode and the buttons. Wider, the stamp hangs over the photo bar’s empty end; on a phone it sits on the photo’s corner.',
  },
]);
