// Dev only (the design lab, pages/dev/DesignLabPage.jsx): a ticked One Shot's dialog
// (components/oneShots/OneShotDialog.jsx, its hero and OneShotTickDetails), drawn several ways
// (22 Dec 2026, the user's wish: "can you try some redesigns for this more in the sites style").
// The first is the dialog as it is now; the one the user picks will say (now).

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
    id: 'log',
    name: 'Sighting log',
    about: 'A shorter photo with only the name and list over it. Under its gold line a lighter strip with when, where and who saw it side by side, each with its gold icon over small gold capitals, so the seen line isn’t said twice. The note in italics after a gold quote mark. The photos as five frames in a row, the empty ones dashed with a plus, so how many more fit shows itself. Edit and Share side by side, “Take it off” small under them.',
  },
  {
    id: 'stamp',
    name: 'Stamped',
    about: 'The seen line becomes a gold rubber stamp pressed over the photo’s foot: the place over its top, the day under it, “Seen” in its middle. Beside it who saw it and the note, then the photos as a strip of white prints and the three buttons.',
  },
  {
    id: 'pass',
    name: 'Sighting pass',
    about: 'As the sign-in pages’ pass: the photo as a band across the top, then the list between gold lines, the name in gold capitals over a gold rule, the day and place as a pass’s route in large lettering, the note, a dashed perforation punched at both ends, and a stub with the photos, a barcode and the buttons.',
  },
  {
    id: 'gallery',
    name: 'Photos first',
    about: 'The photo is the dialog’s main part: the name, list and seen line at its foot, “1 / 3” in its corner, and the photos as a strip joined under it on the lighter strip, the one showing ringed in gold. Then who saw it and the note, and the three buttons with icons.',
  },
  {
    id: 'postcard',
    name: 'Postcard home',
    about: 'Under the photo the tick as a cream postcard: the note as its message, signed by who saw it, and on its right the item’s picture as a perforated postage stamp with a red postmark of the day, over the place and day on dashed address lines. The photos and buttons under it.',
  },
  {
    id: 'split',
    name: 'Side by side',
    about: 'Wider, for a computer, so nothing needs scrolling: the photo and its strip of photos on the left; on the right the list, the name in gold capitals over a gold rule, when, where and who in rows ruled in gold, the note and the buttons. As wide as a phone, it’s one column, as now.',
  },
  {
    id: 'ticket',
    name: 'Stamped ticket (your mix, now on the site)',
    about: 'Your pick of the others: the dialog as it is now (1), with the gold “Seen” stamp (3) pressed over the photo’s foot in place of the seen line, the photo bar (5) joined under the photo, and the rest as the pass (4): the day and place as its route, who saw it and the note, a perforation punched at both ends, and a stub with “Life’s One Shots”, a barcode and the buttons. Wider, the stamp hangs over the photo bar’s empty end; on a phone it sits on the photo’s corner.',
  },
]);
