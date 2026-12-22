// Dev only (the design lab, pages/dev/DesignLabPage.jsx): "Send a postcard" (components/postcards/
// PostcardMakerDialog.jsx), drawn several ways (22 Dec 2026, the user's wish: "need some redesign for
// the postcard creation page .. do them in the dev page as usual"). The first is the maker as it is
// now; the one the user picks will say (now). The user picked Folding tickets the same day ("use version
// 6 in the site"), and the others were taken off ("delete the other versions we didnt use").

export const POSTCARD_MAKER_DESIGNS = Object.freeze([
  {
    id: 'folding',
    name: 'Folding tickets (now)',
    about: 'Each part a slim ticket with its icon on a stub, its name and what’s chosen, folding open under itself one at a time, the card on the right staying where it is. The user’s pick, now the site’s (components/postcards/PostcardMakerDialog.jsx); the other designs were taken off the lab.',
  },
]);
